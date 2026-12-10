from pyexpat.errors import messages

from llamba.chatmodels.chat_model import BaseChatModel
from llamba.util.strings.language_manager import get_string
from llamba.util.clock import Clock
from importlib.resources import files
from typing import Callable
import pandas as pd


'''
feats -- list of strings: features that are analyzed by the initialized module
prepare_data -- function that runs on data before it's passed to the module's predict function
shap -- pandas DataFrame containing columns "feat", "value" with SHAP values for the given model
shap_radical -- pandas DataFrame containing columns "feat", "shap_low", "shap_high", "shap_low_desc", "shap_high_desc"
'''
class Module:
    def __init__(self, feats: list[str], 
                 prepare_data: Callable = None, 
                 shap: pd.DataFrame = None,
                 shap_radicals: pd.DataFrame = None):
        self.name = ""
        self.module_type = ""
        self.chat_model = BaseChatModel()
        self.document_repo = None
        self.clock: Clock = ""
        self.condition = ""
        self.answer = ""
        self.feats = feats
        self.language = "ru"
        self.clock = None
        self.prepare_data = prepare_data
        self.shap = shap
        self.shap_radicals = shap_radicals

    def analyze_shap(self):
        shap_analysis = []
        merged = self.shap.merge(self.shap_radicals, on="feat", how="inner")
        
        for _, row in merged.iterrows():
            if row["value"] < row["shap_low"]:
                shap_analysis.append(
                    f"{row['feat']}: value = {row['value']}. "
                    f"{row['shap_low_desc']}"
                )

            elif row["value"] > row["shap_high"]:
                shap_analysis.append(
                    f"{row['feat']}: value = {row['value']}. "
                    f"{row['shap_high_desc']}"
                )

        return "\n".join(shap_analysis)
        
    def specify_clock_name(self, name: str, doi: str):
        self.clock = Clock(name, doi)

    def describe_feats(self):
        answer = ""
        column_name = "Description-RU" if self.language == "ru" else "Description-EN"
        path = files("llamba") / "data" / "parameter-descriptions.xlsx"
        descriptions_df = pd.read_excel(path)
        feats_description = descriptions_df[descriptions_df["Parameter"].isin(self.feats)]
        mapping = feats_description.set_index("Parameter")[column_name].to_dict()
        for key, value in mapping.items():
            answer += f"{key}: \n {value}\n"
        self.answer += answer

    # Prompt querying
    def query_prompt(self, prompt: str):
        if self.document_repo:
            try:
                context = self.document_repo.search(prompt)
                prompt += get_string("context", context=context)
            except:
                pass
        if self.clock:
            clock_prompt = get_string("clock", clock_name=self.clock.name, clock_doi=self.clock.doi)
            prompt = clock_prompt + prompt
        res = self.chat_model.query(prompt=prompt)[1]
        return res

    def query_prompts(self, prompts: list):
        answer = ""
        for prompt in prompts:
            res = self.query_prompt(prompt)
            answer += res
            answer += '\n\n'
        return answer

    def analyze(self, data: pd.DataFrame):
        pass