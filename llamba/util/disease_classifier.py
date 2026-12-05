from llamba.util.module import Module
from llamba.util.strings.language_manager import get_string
import pandas as pd


class DiseaseClassifier(Module):
    def __init__(self, model, disease_name: str, **kwargs):
        super().__init__(**kwargs)
        self.name = disease_name
        self.module_type = "disease_classifier"
        self.model = model

    def analyze(self, data: pd.DataFrame, **kwargs):
        self.subtype, self.subtype_txt = self.predict_subtype(data)
        subtype_probability = self.predict_subtype_probability(data)
        self.answer += get_string("classifier_answer", name=self.name, subtype=self.subtype_txt, percent=subtype_probability)
        #self.describe_feats()
        return {'analysis': self.answer}

    def predict_subtype(self, data: pd.DataFrame):
        subtype, subtype_txt = self.model.predict_subtype(data)
        return subtype, subtype_txt

    def predict_subtype_probability(self, data: pd.DataFrame, **kwargs):
        subtype_probability = self.model.predict_subtype_proba(data)
        return subtype_probability[0][self.subtype][0] * 100