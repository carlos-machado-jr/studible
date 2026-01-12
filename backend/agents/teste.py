# pip install agno google-genai

import os
from agno.agent import Agent
from agno.models.google import Gemini
from agno.utils.audio import write_wav_audio_to_file

from dotenv import load_dotenv
load_dotenv()

# Configuração do agente TTS com multi-speaker
agent_tts = Agent(
    model=Gemini(
        id="gemini-2.5-flash-preview-tts",
        response_modalities=["AUDIO"],
        seed=20,
        # top_k=1,
        # top_p=1.0,
        speech_config={
            "multi_speaker_voice_config": {
                "speaker_voice_configs": [
                    {
                        "speaker": "Especialista",
                        "voice_config": {
                            "prebuilt_voice_config": {"voice_name": "Achird"}
                        }
                    },
                    {
                        "speaker": "Curioso",
                        "voice_config": {
                            "prebuilt_voice_config": {"voice_name": "Aoede"}
                        }
                    }
                ]
            }
        },
    ),
    
)

# Roteiro breve de podcast para teste
roteiro_podcast = """
You are creating a podcast script with two hosts, in a didactic, fluid, and engaging conversation format, for Chapter 10 - Model Context Protocol (MCP) (code) from the book "Agentic Design Patterns".

One host is the book expert: explains the concepts, provides historical context, connects ideas, and guides the conversation.

The other host is curious: represents the listener, asks questions, raises concerns, requests practical examples, and provokes reflection.

The tone should be natural and spoken, never academic or lecture-like.

Use questions, analogies, and everyday examples to make the ideas clear and applicable.

Read this podcast dialogue naturally in Brazilian Portuguese.

Speaker 1 is "Jorge," the male expert host with a deep, calm, authoritative voice. He explains concepts clearly like a knowledgeable professor.

Speaker 2 is "Liah," the female curious co-host with a bright, energetic, enthusiastic voice. She asks questions and reacts with genuine interest.

The goal is to help the listener deeply understand the book's central messages and reflect on how to apply them to real life.

Write the entire script as dialogue, optimized for audio:


Especialista: Olá, Liah. Hoje vamos mergulhar fundo no Capítulo 10 do livro "Agentic Design Patterns", que trata do Model Context Protocol, ou MCP. Este capítulo é fundamental porque aborda como tiramos os LLMs da caixa de texto e os conectamos com o mundo real.

Curioso: O MCP? Isso parece ser a espinha dorsal para fazer um LLM agir de verdade, certo? A pergunta guia que eu tenho é: o que exatamente o MCP padroniza e por que ele é necessário se já temos chamadas de função?

Especialista: Exatamente, Liah. O MCP é o que permite que LLMs interajam com o ambiente externo, acessando dados atuais, usando software externo e executando tarefas operacionais. Ele fornece uma interface padronizada para essa integração. E a necessidade dele surge justamente para resolver a complexidade de integrar LLMs com sistemas diversos sem criar uma integração customizada para cada um.

Curioso: Você mencionou que ele opera em uma arquitetura cliente-servidor. Poderia detalhar o que são esses clientes e servidores no contexto do MCP?

Especialista: Claro. O MCP opera sob uma arquitetura cliente-servidor. O Servidor MCP é quem expõe as capacidades externas. Essas capacidades são categorizadas em três componentes principais: Recursos, que são dados estáticos como um registro de banco de dados; Ferramentas, que são funções executáveis como enviar um e-mail; e Prompts, que são modelos interativos para guiar a interação. O Cliente MCP, que pode ser a aplicação hospedeira do LLM ou o próprio agente de IA, consome esses elementos expostos pelo servidor.

Curioso: Entendi a estrutura básica. Mas você tocou em um ponto crítico: a qualidade da API subjacente. Se o MCP é só o protocolo de comunicação, ele não garante que a ferramenta exposta seja boa para o agente, certo?


"""

# Gerar o áudio
print("Gerando áudio do podcast...")
run_output = agent_tts.run(roteiro_podcast)

# Salvar o arquivo
if run_output.response_audio is not None:
    audio_data = run_output.response_audio.content
    write_wav_audio_to_file("podcast_novo_seed_1.wav", audio_data)
    print("✅ Áudio salvo em: podcast_teste_seed_1.wav")
else:
    print("❌ Erro: Nenhum áudio foi gerado")
