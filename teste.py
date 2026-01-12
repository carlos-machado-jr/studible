from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.models.groq import Groq
from agno.models.google import Gemini
from dotenv import load_dotenv
load_dotenv()




assis = Agent(
    model=Gemini(),
    debug_mode=True,
    instructions=[
        "Você é um assistente especializado em processar e estruturar textos de livros.",
        "Sua tarefa é limpar e organizar o texto extraído de PDFs, removendo cabeçalhos, rodapés e artefatos.",
        "Corrija quebras de linha no meio de sentenças para garantir fluidez.",
        "Identifique os 5 a 10 conceitos-chave principais para uma discussão de podcast.",
        "Retorne SEMPRE um JSON válido com as chaves 'texto_limpo' e 'conceitos_chave'."
    ],
)

assis.print_response("O que é a IA?")