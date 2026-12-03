import json, os
from functools import lru_cache
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from src.preprocessing.feature_schema import MODES

_mongo_client=None
_mongo_uri=None

@lru_cache(maxsize=8)
def _load_forest_pipeline(path):
    return joblib.load(path)

@lru_cache(maxsize=4)
def _load_dnn_bundle(root,mode,arch):
    from src.models.multitask_dnn import build_multitask
    folder=Path(root)/"versions"/f"{mode}_dnn_{arch}"
    if not (folder/"architecture.json").exists(): raise RuntimeError(f"{mode} DNN artifacts are missing")
    meta=json.loads((folder/"architecture.json").read_text(encoding="utf-8"))
    preprocessor=joblib.load(folder/"preprocessor.joblib")
    model=build_multitask(meta["input_dim"],tuple(meta["widths"]),meta["dropout"],meta["learning_rate"],meta["loss_weights"])
    import tensorflow as tf
    tf.train.Checkpoint(model=model).restore(str(folder/"weights")).expect_partial()
    calibrator=json.loads((folder/"calibrator.json").read_text(encoding="utf-8"))
    return preprocessor,model,calibrator

class Predictor:
    def __init__(self, root=None): self.root=Path(root or os.getenv("PIVOT_ARTIFACT_DIR","artifacts"))
    def predict_one(self, mode, features, model_type="dnn"):
        return self.predict_batch(mode, [features], model_type)[0]

    def predict_batch(self, mode, records, model_type="dnn"):
        cols=MODES[mode]
        x=pd.DataFrame([{c:record[c] for c in cols} for record in records],columns=cols)
        if model_type=="dnn":
            from src.models.multitask_dnn import predict as predict_dnn
            selection_path=self.root/"metadata"/"dnn_selection.json"
            selection=json.loads(selection_path.read_text(encoding="utf-8")) if selection_path.exists() else {"full":"A2","early":"A2"}
            arch=selection[mode]
            prep,model,cal=_load_dnn_bundle(str(self.root.resolve()),mode,arch)
            z=prep.transform(x)
            grade,probs=predict_dnn(model,z)
            from src.evaluation.calibration import apply_temperature
            probs=apply_temperature(probs,cal["temperature"])
            outputs=[]
            for grade_value,probability in zip(grade,probs):
                grade_value=float(grade_value); cat=int(np.argmax(probability))
                grade_cat=0 if grade_value<=9 else 1 if grade_value<=13 else 2
                outputs.append({"mode":mode,"grade":grade_value,"class_id":cat,
                    "class_name":["At Risk","Satisfactory","Strong"][cat],
                    "probabilities":[float(v) for v in probability],"disagreement":cat!=grade_cat,
                    "grade_implied_class":grade_cat,"model":"multitask_dnn",
                    "model_version":mode+"_dnn_"+arch})
            return outputs
        regp=self.root/"versions"/f"{mode}_rf_regression"/"pipeline.joblib"
        clsp=self.root/"versions"/f"{mode}_rf_classification"/"pipeline.joblib"
        if not regp.exists() or not clsp.exists(): raise RuntimeError("Trained Random Forest artifacts are missing; run python -m src.training.train")
        reg,cls=_load_forest_pipeline(str(regp.resolve())),_load_forest_pipeline(str(clsp.resolve()))
        grades=np.clip(reg.predict(x),0,20); probs=cls.predict_proba(x)
        labels=cls.named_steps["model"].classes_.tolist()
        calpath=self.root/"versions"/f"{mode}_rf_classification"/"calibrator.json"
        if calpath.exists():
            from src.evaluation.calibration import apply_temperature
            probs=apply_temperature(probs,json.loads(calpath.read_text(encoding="utf-8"))["temperature"])
        outputs=[]
        for grade_value,probability in zip(grades,probs):
            grade_value=float(grade_value)
            full=[float(probability[labels.index(i)]) if i in labels else 0. for i in range(3)]
            cat=int(np.argmax(full)); grade_cat=0 if grade_value<=9 else 1 if grade_value<=13 else 2
            outputs.append({"mode":mode,"grade":grade_value,"class_id":cat,
                "class_name":["At Risk","Satisfactory","Strong"][cat],"probabilities":full,
                "disagreement":cat!=grade_cat,"grade_implied_class":grade_cat,
                "model":"random_forest","model_version":mode+"_rf_v1"})
        return outputs

predictor=Predictor()

def mongo_collection(name="predictions"):
    global _mongo_client,_mongo_uri
    uri=os.getenv("MONGODB_URI")
    if not uri: return None
    from pymongo import MongoClient
    if _mongo_client is None or _mongo_uri!=uri:
        if _mongo_client is not None: _mongo_client.close()
        _mongo_client=MongoClient(uri,serverSelectionTimeoutMS=2500)
        _mongo_uri=uri
        try: _mongo_client.admin.command("ping")
        except Exception:
            _mongo_client.close(); _mongo_client=None; _mongo_uri=None
            raise
    return _mongo_client[os.getenv("MONGODB_DATABASE","pivot")][name]
