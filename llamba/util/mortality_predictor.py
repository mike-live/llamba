from llamba.util.module import Module
from llamba.util.strings.language_manager import get_string
import pandas as pd
import numpy as np

class MortalityPredictor(Module):
    def __init__(self, model, disease_name: str, **kwargs):
        super().__init__(**kwargs)
        self.name = disease_name
        self.module_type = "mortality_predictor"
        self.mortality_predictor = model

    # Accepts data as a pandas DataFrame, containing necessary features and their values
    def analyze(self, data: pd.DataFrame, **kwargs):
        mortality = self.mortality_predictor.predict_mortality(data)
        self.answer += get_string("mortality_opening", name=self.name)
        if np.isclose(mortality, 1.0):
            self.answer += get_string("mortality_1")
        else:
            self.answer += get_string("mortality_0")

        if self.clock:
            self.answer += '\n' + self.explain(data)
        if type(self.shap) is pd.DataFrame and type(self.shap_radicals) is pd.DataFrame:
            self.answer += self.analyze_shap()
        #self.describe_feats()
        return {'analysis': self.answer}

    def produce_explanation_prompt(self, data: pd.DataFrame):
        explanation_prompt = get_string("mortality_explanation_prompt", name=self.name)
        for feat in self.feats:
            feat_data = f"{feat}: {data[feat]}\n"
        explanation_prompt += '\n' + feat_data
        return explanation_prompt

    def explain(self, data):
        explanation_prompt = self.produce_explanation_prompt(data)
        explanation = self.query_prompt(explanation_prompt)
        return explanation