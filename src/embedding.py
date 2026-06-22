import warnings
# Suppress the deprecation warnings from google-generativeai package
warnings.filterwarnings("ignore", category=FutureWarning)

import google.generativeai as genai
from chromadb import EmbeddingFunction, Documents, Embeddings

class GeminiEmbeddingFunction(EmbeddingFunction):
    """
    A custom embedding function for ChromaDB that utilizes the modern google-generativeai
    SDK directly, avoiding configuration bugs in Chroma's built-in wrapper.
    """
    def __init__(self, api_key: str, model_name: str = "models/text-embedding-004"):
        self.model_name = model_name
        genai.configure(api_key=api_key)

    def __call__(self, input: Documents) -> Embeddings:
        # Generate embeddings using Google's generative AI client
        response = genai.embed_content(
            model=self.model_name,
            content=input,
            task_type="retrieval_document"
        )
        return response['embedding']
