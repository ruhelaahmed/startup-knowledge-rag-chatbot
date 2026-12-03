# prompt.py
import yaml
import logging
from langchain_core.prompts import ChatPromptTemplate

logger = logging.getLogger("prompt_loader")
logger.setLevel(logging.INFO)
if not logger.handlers:
    h = logging.StreamHandler()
    h.setFormatter(logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s"))
    logger.addHandler(h)

def load_prompt_template(yaml_path: str = "prompt.yaml", key: str = "rag_answer_prompt") -> ChatPromptTemplate:
    with open(yaml_path, "r", encoding="utf-8") as f:
        doc = yaml.safe_load(f)
    if key not in doc:
        raise KeyError(f"Prompt key '{key}' not found in {yaml_path}")
    prompt_str = doc[key]
    logger.info("Loaded prompt from %s (%s)", yaml_path, key)
    return ChatPromptTemplate.from_template(prompt_str)

prompt_template = load_prompt_template()
