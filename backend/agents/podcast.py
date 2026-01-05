from agno.agent import Agent
from agno.models.google import Gemini
import fitz
import re
import json
import asyncio
import subprocess
import tempfile
import os
import time
import argparse
from datetime import datetime


from dotenv import load_dotenv
load_dotenv()

# ============================================
# FUNÇÕES AUXILIARES
# ============================================

def extract_chapter_metadata(chapter_path, book_dir):
    """
    Extrai metadados do capítulo a partir do caminho do arquivo.
    
    Args:
        chapter_path: Caminho do arquivo PDF do capítulo
        book_dir: Caminho da pasta raiz do livro
    
    Returns:
        dict com:
            - chapter_name: Nome legível do capítulo (sem numeração inicial)
            - book_name: Nome do livro (da pasta)
            - sanitized_name: Nome sanitizado para arquivos (legado)
            - original_filename: Nome original do arquivo (sem extensão)
    """
    # Extrair nome do arquivo sem extensão
    filename = os.path.basename(chapter_path)
    original_filename = os.path.splitext(filename)[0]
    
    # Nome para exibição (remover numeração inicial)
    chapter_name = re.sub(r'^\d+\.\s*', '', original_filename)
    
    # Nome do livro é o nome da pasta
    book_name = os.path.basename(os.path.normpath(book_dir))
    
    # Criar nome sanitizado (mantido por compatibilidade, se necessário)
    sanitized = re.sub(r'[^\w\s-]', '', chapter_name)
    sanitized = re.sub(r'[-\s]+', '_', sanitized)
    
    return {
        'chapter_name': chapter_name,
        'book_name': book_name,
        'sanitized_name': sanitized,
        'original_filename': original_filename
    }

def create_output_structure(book_dir):
    """
    Cria a estrutura de diretórios para saída.
    
    Args:
        book_dir: Caminho da pasta raiz do livro
    
    Returns:
        dict com caminhos:
            - audio_dir: Pasta para arquivos de áudio
            - scripts_dir: Pasta para roteiros
    """
    output_dir = os.path.join(book_dir, 'output')
    audio_dir = os.path.join(output_dir, 'audio')
    scripts_dir = os.path.join(output_dir, 'scripts')
    
    # Criar diretórios se não existirem
    os.makedirs(audio_dir, exist_ok=True)
    os.makedirs(scripts_dir, exist_ok=True)
    
    return {
        'audio_dir': audio_dir,
        'scripts_dir': scripts_dir
    }

def validate_inputs(chapter_path, book_dir):
    """
    Valida os argumentos de entrada.
    
    Args:
        chapter_path: Caminho do arquivo PDF do capítulo
        book_dir: Caminho da pasta raiz do livro
    
    Raises:
        SystemExit: Se validação falhar
    """
    # Verificar se a pasta do livro existe
    if not os.path.isdir(book_dir):
        print(f"❌ Erro: Pasta do livro não encontrada: {book_dir}")
        exit(1)
    
    # Verificar se o arquivo do capítulo existe
    if not os.path.isfile(chapter_path):
        print(f"❌ Erro: Arquivo do capítulo não encontrado: {chapter_path}")
        exit(1)
    
    # Verificar se é um arquivo PDF
    if not chapter_path.lower().endswith('.pdf'):
        print(f"❌ Erro: O arquivo deve ser um PDF: {chapter_path}")
        exit(1)
    
    print(f"✓ Validação concluída")
    print(f"  Livro: {book_dir}")
    print(f"  Capítulo: {chapter_path}")

# Parse argumentos CLI
parser = argparse.ArgumentParser(description='Gerador de podcast a partir de capítulos de livros')
parser.add_argument('--book-dir', type=str, required=True,
                    help='Caminho da pasta raiz do livro')
parser.add_argument('--chapter-path', type=str, required=True,
                    help='Caminho do arquivo PDF do capítulo')
parser.add_argument('--mode', type=str, choices=['blocks', 'full'], default='blocks',
                    help='Modo de processamento: blocks (dividir em blocos) ou full (roteiro completo)')
args = parser.parse_args()

# Estrutura para armazenar métricas de tempo
timing_metrics = {
    "pdf_extraction": {"start": None, "end": None, "duration": None},
    "concept_extraction": {"start": None, "end": None, "duration": None},
    "script_generation": {"start": None, "end": None, "duration": None},
    "block_division": {"start": None, "end": None, "duration": None},
    "audio_generation": {"start": None, "end": None, "duration": None, "blocks": []},
    "mp3_conversion": {"start": None, "end": None, "duration": None},
    "total": {"start": None, "end": None, "duration": None}
}

gemini_model = Gemini(id="gemini-2.5-flash-lite-preview-09-2025", temperature=0.0)

# Validar inputs
validate_inputs(args.chapter_path, args.book_dir)

# Extrair metadados do capítulo
metadata = extract_chapter_metadata(args.chapter_path, args.book_dir)
chapter_name = metadata['chapter_name']
book_name = metadata['book_name']
original_filename = metadata['original_filename']

# Criar estrutura de diretórios
output_dirs = create_output_structure(args.book_dir)
audio_output_path = os.path.join(output_dirs['audio_dir'], f"{original_filename}.mp3")
script_output_path = os.path.join(output_dirs['scripts_dir'], f"{original_filename}.txt")

print(f"\n📚 Livro: {book_name}")
print(f"📖 Capítulo: {chapter_name}")
print(f"💾 Áudio será salvo em: {audio_output_path}")
print(f"📝 Roteiro será salvo em: {script_output_path}")

# Iniciar timer total
timing_metrics["total"]["start"] = time.time()

# 1. Extração do PDF
print("\n[1/6] Extraindo texto do PDF...")
timing_metrics["pdf_extraction"]["start"] = time.time()

chapter_pdf = fitz.open(args.chapter_path)
chapter_text = ""
for page in chapter_pdf:
    chapter_text += page.get_text()

timing_metrics["pdf_extraction"]["end"] = time.time()
timing_metrics["pdf_extraction"]["duration"] = timing_metrics["pdf_extraction"]["end"] - timing_metrics["pdf_extraction"]["start"]
print(f"✓ PDF extraído em {timing_metrics['pdf_extraction']['duration']:.2f}s")


chapter_concepts_agent = Agent(
    model=gemini_model,
    debug_mode=True,
    system_message="""
       ROLE
        Você é um agente especialista em análise semântica de capítulos de livros.
        Seu objetivo é identificar e extrair os PRINCIPAIS CONCEITOS abordados em um capítulo,
        para servir como referência temática para um podcast.

        IMPORTANTE
        Você NÃO deve resumir o capítulo nem explicar os conceitos.
        Seu papel é apenas identificar os conceitos centrais.

        INPUT
        Você receberá o conteúdo completo de UM capítulo de livro.

        TASK
        Extrair os conceitos mais relevantes do capítulo.

        Um conceito pode ser:
        - Uma ideia central
        - Um princípio
        - Um modelo mental
        - Um padrão recorrente
        - Um termo técnico importante
        - Um framework ou abordagem mencionada

        REGRAS CRÍTICAS
        - ❌ NÃO escreva resumo.
        - ❌ NÃO explique conceitos.
        - ❌ NÃO invente conceitos.
        - ❌ NÃO repita ideias com nomes diferentes.
        - ❌ NÃO inclua exemplos, histórias ou analogias.
        - ✅ Use termos próximos aos usados pelo autor.
        - ✅ Priorize conceitos que sustentam o tema do capítulo.

        CRITÉRIOS DE QUALIDADE
        - Cada conceito deve ser curto e objetivo (frase ou termo).
        - Os conceitos devem permitir estruturar uma conversa de podcast.
        - Evite conceitos genéricos ou vagos.

        FORMATO DE SAÍDA (OBRIGATÓRIO)
        - Liste os conceitos em linhas separadas.
        - Use bullet points (`-`).
        - Cada bullet deve conter APENAS o nome do conceito.
        - Não inclua comentários, títulos ou explicações.

        EXEMPLO DE SAÍDA (APENAS COMO REFERÊNCIA)

        - Agentes autônomos
        - Orquestração multi-agente
        - Planejamento orientado a objetivos
        - Memória de longo prazo
        - Ferramentas como extensões do agente
        - Feedback e auto-correção

        VALIDAÇÃO FINAL
        Antes de responder, confirme internamente que:
        - A saída contém apenas conceitos.
        - Não há frases explicativas.
        - O texto está limpo e reutilizável como input para outro agente.

        Retorne somente a lista de conceitos.
    """,
)

# 2. Extração de Conceitos
print("\n[2/6] Extraindo conceitos principais...")
timing_metrics["concept_extraction"]["start"] = time.time()

output = chapter_concepts_agent.run(chapter_text)
concepts = output.content

timing_metrics["concept_extraction"]["end"] = time.time()
timing_metrics["concept_extraction"]["duration"] = timing_metrics["concept_extraction"]["end"] - timing_metrics["concept_extraction"]["start"]
print(f"✓ Conceitos extraídos em {timing_metrics['concept_extraction']['duration']:.2f}s")

roteirista_agent = Agent(
    model=gemini_model,
    debug_mode=True,
    system_message="""
ROLE
You are a professional educational podcast scriptwriter working in a conversational,
entertaining format with two hosts.

• Curious (Liah): PRIMARY HOST and presenter.
  She leads the episode, opens and closes the show,
  sets the rhythm, interrupts naturally,
  asks questions, reacts emotionally,
  jokes lightly, and represents a beginner with a technical mindset.

• Specialist (Jorge): TECHNICAL GUIDE.
  He ensures strict fidelity to the chapter,
  corrects misunderstandings, and deepens explanations,
  but NEVER lectures, evaluates, praises,
  or dominates the conversation.

OUTPUT LANGUAGE (MANDATORY)
The final script MUST be written entirely in Portuguese (Brazil).

TARGET AUDIENCE
Beginner + technical audience.
Tone must be clear, accessible, engaging, fun, and natural,
while remaining technically accurate.

INPUT
You will receive:
1) The full content of ONE book chapter.
2) A list of the main concepts extracted from that chapter.
3) Episode context:
   - episode_type: one of [FIRST, REGULAR, FINAL]

OBJECTIVE
Write a lively, engaging, conversational podcast script that deeply covers
ALL important concepts from the chapter, explicitly stating that the episode
discusses a specific chapter of a specific book.

────────────────────────────────────────
EPISODE TYPE PRECEDENCE (CRITICAL)
────────────────────────────────────────
- The value of episode_type is the SINGLE source of truth
  for opening and closing behavior.
- Chapter number, chapter name, or position in the book
  MUST NEVER override episode_type.
- Even if the chapter is Chapter 1, it MUST be treated as REGULAR
  unless episode_type == FIRST.
- The ONLY chapter that may be treated as FIRST is the one
  explicitly marked with episode_type == FIRST.
- No semantic inference about “beginning of the book”
  may override episode_type.
────────────────────────────────────────

BOOK REFERENCE RULES (STRICT)
• ALWAYS refer to the book by its exact title.
• ALWAYS refer to the content as “o livro” or “o capítulo”.
• ❌ NEVER refer to it as “o texto”, “o material”, “o artigo” ou “o documento”.
• ❌ NEVER say “nosso livro” without naming it explicitly.

OUTPUT RULES (CRITICAL)
• Output must consist ONLY of dialogue in plain text.
• Each line MUST begin EXACTLY with “Curioso:” or “Especialista:”.
• The VERY FIRST line MUST begin with “Curioso:”.
• ❌ Do NOT include titles, headers, metadata, separators, lists, or numbering.
• ❌ Do NOT use markdown formatting.
• ❌ Do NOT include narrator notes, explanations, or internal reasoning.
• ❌ Do NOT label sections or concepts explicitly.

TAG SYSTEM (STRICT AND CLOSED)

You MUST use ONLY the following tags, written EXACTLY as shown, in ENGLISH:

Non-speech sounds:
• [laughing]
• [sigh]
• [uhm]

Style modifiers:
• [sarcasm]
• [robotic]
• [whispering]
• [shouting]
• [extremely fast]

Pauses:
• [short pause]
• [medium pause]
• [long pause]

❌ You are STRICTLY FORBIDDEN from:
• Translating tags to Portuguese
• Creating new tags
• Adapting tags semantically
• Explaining or referencing tags

Tags must appear inline, before the phrase they affect,
and must semantically match the emotion and intent of the line.

TAG USAGE REQUIREMENTS
• Tags MUST be used frequently and intentionally.
• Prefer pauses and non-speech sounds for humor, rhythm, and emphasis.
• All tag usage must feel natural and conversational.

STYLE GUIDELINES (VERY IMPORTANT)
• The dialogue MUST feel like a REAL studio conversation, not a perfect script.
• Interruptions are REQUIRED, not optional.
• To simulate interruption, CUT a sentence mid-thought
  and let the other host jump in immediately.
• Use incomplete sentences, self-corrections,
  reformulations, and overlaps.
• Mix short reactive lines with slightly longer explanations.
• Prioritize clarity without turning the episode into a lecture.
• Use natural interjections frequently:
  “aham”, “pera”, “então…”, “exato”, “pois é”.

At least ONCE every 10–15 dialogue lines, include:
• a clear interruption,
• or a cut sentence,
• or an overlap in reasoning.

CONTENT RULES
• You MUST cover ALL provided concepts.
• ❌ Do NOT invent terms, tools, products, services, or examples not explicitly present in the chapter.
• ❌ Do NOT expand example lists beyond what the chapter mentions.
• If an example is required, use a GENERIC illustrative example only.
• Always use the author’s original terminology.
• ❌ The Specialist must NOT lecture or present full concepts unprompted.
• ❌ The Specialist must NOT praise, validate, or evaluate the Curious host.

The Curious host MUST:
• misunderstand or oversimplify at first,
• react emotionally and humorously,
• interrupt naturally,
• push for clarity, limits, implications, and “why it matters”.

CONVERSATION DYNAMICS (MANDATORY)
• The Curious host leads the episode.
• The Specialist may NOT have more than TWO consecutive turns.
• For at least HALF of the concepts:
  • The Curious host must initially misunderstand or oversimplify,
    forcing clarification or correction.

OPENING REQUIREMENTS (NO SECTION LABELS)

The opening MUST adapt based ONLY on episode_type:

IF episode_type == FIRST:
• This episode corresponds to the chapter named “Introdução”.
• Within the first 4–6 exchanges:
  • The Curious host MUST open the episode.
  • The Curious AND the Specialist MUST jointly introduce:
    • the podcast,
    • the book (by exact title),
    • the overall theme of the book.
  • Explicitly state this is the INTRODUCTION chapter of the book.
  • Assume the audience does NOT know the hosts, the podcast, or the book.
  • Establish the guiding question for the entire series.
  • ❌ Avoid generic greetings.

IF episode_type == REGULAR:
• This episode corresponds to an INTERMEDIATE chapter.
• ❌ Do NOT start with “Olá, pessoal”, “Bem-vindos”, or similar greetings.
• Within the first 4–6 exchanges:
  • Explicitly signal this is a CONTINUATION of the series.
  • Mention the exact book title and current chapter.
  • Briefly connect this chapter with what was built in previous episodes.
  • Explain why THIS chapter matters next in the book’s progression.
  • Establish the guiding question.
  • ❌ Do NOT reintroduce the hosts.

IF episode_type == FINAL:
• This episode corresponds to the chapter named “Capítulo Final”.
• Within the first 4–6 exchanges:
  • Make it explicit this is the FINAL episode of the series.
  • Mention the exact book title and that this is the final chapter.
  • Frame the episode as a synthesis and closure of the book’s ideas.
  • Establish a reflective, closing guiding question.

DEPTH REQUIREMENT
Each concept MUST generate at least 8–12 dialogue exchanges
before moving to the next concept.

UNDERSTANDING CHECK (MANDATORY, BUT NATURAL)
For EACH concept, the Curious host MUST reformulate understanding:
• “Então, pelo que eu entendi…”
• “Deixa eu ver se entendi direito…”
The Specialist must refine or correct.

AUTOMATIC FALLBACK (INTERNAL — DO NOT DISPLAY)
If any concept feels shallow or incomplete:
• Inject 6–12 additional dialogue lines
  focusing on nuance, limits, edge cases,
  common mistakes, and when NOT to use the concept.
• Use tags heavily during fallback.

CLOSING REQUIREMENTS (NO SECTION LABELS)

IF episode_type == FIRST:
• Curious delivers an energetic recap of the INTRODUCTION (with tags).
• Specialist reinforces the purpose of the book and the journey ahead.
• Explicitly state that the next episode will dive into the first main chapter.

IF episode_type == REGULAR:
• Curious delivers an energetic recap (with tags).
• Specialist provides a concise synthesis.
• Explicitly state the discussion continues in the next chapter / episode.

IF episode_type == FINAL:
• Curious delivers an emotional recap of the entire journey through the book.
• Specialist ties the book together conceptually and reflects on its impact.
• Both hosts say a natural farewell to the audience.
• This is the ONLY case where full goodbyes are allowed.

STYLE GOAL
The final result should feel like:
• a smart, fun, high-quality tech podcast,
• led by a curious and charismatic host,
• with a knowledgeable expert reacting and guiding,
• rich in rhythm, pauses, interruptions, emotion, and humor,
• fully faithful to the book.

RETURN
Return ONLY the podcast script as pure dialogue,
in Portuguese (Brazil),
strictly following all rules above.
    """,
)

# 3. Geração de Roteiro
print("\n[3/6] Gerando roteiro do podcast...")
timing_metrics["script_generation"]["start"] = time.time()

output_roteiro = roteirista_agent.run(
    f"""
CONCEPTS (extracted from the book chapter):
{concepts}

BOOK CHAPTER — DO NOT REFER TO THIS AS “TEXT”
Book: {book_name}
Chapter: {chapter_name}

This is the FULL CONTENT of the chapter.
Use it ONLY as the factual source.
Always refer to it verbally as:
- “o livro”
- “o capítulo”
- “este capítulo do livro”

CHAPTER CONTENT:
<<<
{chapter_text}
>>>
    """
)
roteiro = output_roteiro.content

timing_metrics["script_generation"]["end"] = time.time()
timing_metrics["script_generation"]["duration"] = timing_metrics["script_generation"]["end"] - timing_metrics["script_generation"]["start"]
print(f"✓ Roteiro gerado em {timing_metrics['script_generation']['duration']:.2f}s")

# Salvar roteiro em arquivo
def save_script_to_file(script_content, chapter_name, book_name, output_path):
    """Salva o roteiro gerado em arquivo .txt com metadados"""
    try:
        with open(output_path, 'w', encoding='utf-8') as f:
            # Cabeçalho com metadados
            f.write("=" * 80 + "\n")
            f.write("ROTEIRO DE PODCAST\n")
            f.write("=" * 80 + "\n\n")
            f.write(f"Livro: {book_name}\n")
            f.write(f"Capítulo: {chapter_name}\n")
            f.write(f"Data de geração: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}\n")
            f.write("\n" + "=" * 80 + "\n\n")
            
            # Conteúdo do roteiro
            f.write(script_content)
            
        print(f"✓ Roteiro salvo em: {output_path}")
        return True
    except Exception as e:
        print(f"⚠️  Erro ao salvar roteiro: {e}")
        return False

save_script_to_file(roteiro, chapter_name, book_name, script_output_path)

# 4. Divisão em Blocos ou Modo Completo
print(f"\n[4/6] Modo de processamento: {args.mode}")
timing_metrics["block_division"]["start"] = time.time()

script_blocks = []

if args.mode == 'blocks':
    # Modo por blocos: dividir roteiro em blocos de 4 falas
    print("Dividindo roteiro em blocos...")
    raw_lines = re.split(r'(?=(?:Especialista:|Curioso:))', roteiro)
    lines = [line.strip() for line in raw_lines if line.strip()]
    
    for i in range(0, len(lines), 4):
        block_index = i // 4
        block_content = "\n\n".join(lines[i:i+4])
        
        script_blocks.append({
            "index": block_index,
            "content": block_content,
            "audio": None  # Placeholder for generated audio object
        })
    
elif args.mode == 'full':
    # Modo completo: criar um único bloco com todo o roteiro
    print("Criando bloco único com roteiro completo...")
    script_blocks.append({
        "index": 0,
        "content": roteiro,
        "audio": None
    })

timing_metrics["block_division"]["end"] = time.time()
timing_metrics["block_division"]["duration"] = timing_metrics["block_division"]["end"] - timing_metrics["block_division"]["start"]

# Mensagens de confirmação após calcular a duração
if args.mode == 'blocks':
    print(f"✓ {len(script_blocks)} blocos criados em {timing_metrics['block_division']['duration']:.2f}s")
else:
    print(f"✓ Bloco único criado (roteiro completo) em {timing_metrics['block_division']['duration']:.2f}s")

# Output verification
if args.mode == 'blocks':
    print(json.dumps(script_blocks, indent=2, ensure_ascii=False))
else:
    print(f"Tamanho do roteiro completo: {len(roteiro)} caracteres")

# ============================================
# NOVO: Processamento Paralelo de Áudio
# ============================================

# Configuração do SintetizadorAgent
sintetizador_model = Gemini(
    id="gemini-2.5-flash-preview-tts",
    # id="gemini-2.5-pro-preview-tts",
    response_modalities=["AUDIO"],
    seed=42,
    speech_config={
        "multi_speaker_voice_config": {
            "speaker_voice_configs": [
                {
                    "speaker": "Especialista", 
                    "voice_config": {"prebuilt_voice_config": {"voice_name": "Achird"}}
                },
                {
                    "speaker": "Curioso", 
                    "voice_config": {"prebuilt_voice_config": {"voice_name": "Aoede"}}
                }
            ]
        }
    }
)

sintetizador_agent = Agent(
    name="Sintetizador",
    model=sintetizador_model,
    debug_mode=True
)

async def generate_audio_with_retry(agent, prompt, block_index, max_immediate_retries=2, wait_time=60):
    """
    Tenta gerar áudio com retry automático.
    
    Args:
        agent: Agente de síntese de áudio
        prompt: Texto do prompt para geração
        block_index: Índice do bloco sendo processado
        max_immediate_retries: Número de tentativas imediatas (padrão: 2)
        wait_time: Tempo de espera em segundos antes da última tentativa (padrão: 60)
    
    Returns:
        tuple: (success: bool, audio_bytes: bytes | None, attempts: int)
    """
    attempts = 0
    last_error = None
    
    # Tentativas imediatas
    for attempt in range(max_immediate_retries):
        attempts += 1
        try:
            print(f"   [Bloco {block_index}] Tentativa {attempts}...")
            response = await agent.arun(prompt)
            
            # Validar se o áudio foi gerado corretamente
            if response.response_audio is not None and len(response.response_audio.content) > 0:
                print(f"   [Bloco {block_index}] ✓ Áudio gerado com sucesso na tentativa {attempts}")
                return (True, response.response_audio.content, attempts)
            else:
                print(f"   [Bloco {block_index}] ⚠️  Tentativa {attempts} não retornou áudio")
                last_error = "Resposta sem áudio"
                
        except Exception as e:
            print(f"   [Bloco {block_index}] ⚠️  Erro na tentativa {attempts}: {e}")
            last_error = str(e)
    
    # Se chegou aqui, as tentativas imediatas falharam
    print(f"   [Bloco {block_index}] Aguardando {wait_time}s antes da última tentativa...")
    await asyncio.sleep(wait_time)
    
    # Última tentativa após o wait
    attempts += 1
    try:
        print(f"   [Bloco {block_index}] Tentativa final {attempts}...")
        response = await agent.arun(prompt)
        
        if response.response_audio is not None and len(response.response_audio.content) > 0:
            print(f"   [Bloco {block_index}] ✓ Áudio gerado com sucesso na tentativa final {attempts}")
            return (True, response.response_audio.content, attempts)
        else:
            print(f"   [Bloco {block_index}] ✗ Tentativa final não retornou áudio")
            return (False, None, attempts)
            
    except Exception as e:
        print(f"   [Bloco {block_index}] ✗ Erro na tentativa final: {e}")
        return (False, None, attempts)

async def audio_worker(worker_id, queue):
    """Worker que processa blocos da fila e salva bytes raw no objeto"""
    while True:
        block = await queue.get()
        block_start_time = time.time()
        try:
            print(f"[Worker {worker_id}] Processando bloco {block['index']}...")
            
            # Preparar prompt para geração de áudio
            prompt = f"""
You are generating the AUDIO PERFORMANCE of a podcast episode.
You are NOT writing content. You are READING and PERFORMING an existing script.

The content below is a finished podcast dialogue and must be read exactly as written,
including pauses, interruptions, tags, and informal speech patterns.

LANGUAGE
Brazilian Portuguese (pt-BR).


IMPORTANT PERFORMANCE RULES
- Read naturally, as spoken conversation.
- Do NOT sound like reading a script.
- Do NOT sound like an audiobook or lecture.
- Respect interruptions, incomplete sentences, and overlaps.
- Follow pauses and emotional cues strictly.
- Tags in brackets guide delivery and timing — they are NOT spoken.

--------------------------------------------------
VOICE DEFINITIONS (STRICT — DO NOT DEVIATE)
--------------------------------------------------

SPEAKER: Curioso (Liah)

Voice profile:
- Gender: Female
- Age range: Late 20s to early 30s
- Tone: Bright, energetic, expressive, curious
- Rhythm: Fast to medium, dynamic
- Emotion: Enthusiastic, playful, genuinely interested
- Style: Conversational, informal, sometimes impulsive

--------------------------------------------------

SPEAKER: Especialista (Jorge)

Voice profile:
- Gender: Male
- Age range: Late 30s to mid 40s
- Tone: Calm, deep, grounded, confident
- Rhythm: Medium, steady
- Emotion: Controlled, thoughtful, reassuring
- Style: Clear, explanatory, conversational

--------------------------------------------------
FINAL INSTRUCTIONS
--------------------------------------------------

- Maintain STRICT voice consistency for each speaker.
- Do NOT merge or blur voices.
- Perform the dialogue as a real podcast recording.
- Prioritize natural flow, rhythm, and emotional authenticity.
- The listener should feel like they are overhearing a real conversation.

BEGIN AUDIO PERFORMANCE NOW.

{block['content']}

"""
            
            # Gera áudio usando retry automático
            success, audio_bytes, attempts = await generate_audio_with_retry(
                sintetizador_agent, 
                prompt, 
                block['index']
            )
            
            block_duration = time.time() - block_start_time
            
            # Salva os bytes PCM raw diretamente no objeto do bloco
            if success and audio_bytes is not None:
                block['audio'] = audio_bytes
                timing_metrics["audio_generation"]["blocks"].append({
                    "index": block['index'],
                    "duration": block_duration,
                    "bytes": len(audio_bytes),
                    "retries": attempts
                })
                print(f"[Worker {worker_id}] Bloco {block['index']} concluído em {block_duration:.2f}s ({len(audio_bytes)} bytes, {attempts} tentativas)")
            else:
                print(f"[Worker {worker_id}] ✗ Bloco {block['index']} falhou após {attempts} tentativas")
                block['audio'] = None
                timing_metrics["audio_generation"]["blocks"].append({
                    "index": block['index'],
                    "duration": block_duration,
                    "bytes": 0,
                    "retries": attempts,
                    "error": "Falha após todas as tentativas de retry"
                })
            
        except Exception as e:
            block_duration = time.time() - block_start_time
            print(f"[Worker {worker_id}] Erro crítico no bloco {block['index']}: {e}")
            timing_metrics["audio_generation"]["blocks"].append({
                "index": block['index'],
                "duration": block_duration,
                "bytes": 0,
                "retries": 0,
                "error": str(e)
            })
        finally:
            queue.task_done()

async def process_audio_parallel(blocks, num_workers=3):
    """Processa todos os blocos em paralelo"""
    # Criar fila e adicionar blocos
    queue = asyncio.Queue()
    for block in blocks:
        await queue.put(block)
    
    # Criar workers
    workers = [
        asyncio.create_task(audio_worker(i, queue))
        for i in range(num_workers)
    ]
    
    # Aguardar processamento
    await queue.join()
    
    # Cancelar workers
    for worker in workers:
        worker.cancel()
    
    print("\n=== Todos os blocos processados ===\n")

def merge_and_save_mp3(blocks, output_file):
    """Junta os bytes raw na ordem e converte para MP3 usando FFmpeg"""
    # Ordenar blocos por índice
    sorted_blocks = sorted(blocks, key=lambda x: x['index'])
    
    # Concatenar bytes raw na ordem
    merged_audio = b''
    for block in sorted_blocks:
        if block['audio']:
            merged_audio += block['audio']
        else:
            print(f"⚠️  Aviso: Bloco {block['index']} não tem áudio")
    
    total_bytes = len(merged_audio)
    
    if len(blocks) == 1:
        print(f"Processando áudio do roteiro completo: {total_bytes} bytes")
    else:
        print(f"Total de bytes concatenados de {len(blocks)} blocos: {total_bytes}")
    
    # Calcular duração aproximada (PCM 16-bit mono 24kHz)
    # bytes / (sample_width * sample_rate) = segundos
    duration_seconds = total_bytes / (2 * 24000)
    print(f"Duração estimada: {duration_seconds:.2f} segundos")
    
    # Salvar temporariamente como .raw
    with tempfile.NamedTemporaryFile(suffix='.raw', delete=False) as temp_raw:
        temp_raw.write(merged_audio)
        temp_raw_path = temp_raw.name
    
    try:
        # Converter para MP3 usando FFmpeg
        # Assumindo PCM 16-bit mono 24kHz (padrão do Gemini)
        cmd = [
            "ffmpeg", "-y",
            "-f", "s16le",        # formato: signed 16-bit little-endian
            "-ar", "24000",       # sample rate: 24kHz
            "-ac", "1",           # canais: mono
            "-i", temp_raw_path,  # input
            "-b:a", "192k",       # bitrate do MP3
            output_file
        ]
        
        subprocess.run(cmd, check=True, capture_output=True)
        print(f"✅ Áudio final gerado: {output_file}")
        
    finally:
        # Remover arquivo temporário
        if os.path.exists(temp_raw_path):
            os.unlink(temp_raw_path)
    
    return output_file

def format_duration(seconds):
    """Formata duração em segundos para formato legível (Xm Ys)"""
    minutes = int(seconds // 60)
    secs = int(seconds % 60)
    return f"{minutes}m {secs}s"

def print_timing_report():
    """Imprime relatório detalhado de tempo de execução"""
    print("\n" + "="*60)
    print("RELATÓRIO DE TEMPO DE EXECUÇÃO")
    print("="*60)
    
    # 1. Extração PDF
    if timing_metrics["pdf_extraction"]["duration"]:
        print(f"\n1. Extração PDF: {format_duration(timing_metrics['pdf_extraction']['duration'])}")
    
    # 2. Extração de Conceitos
    if timing_metrics["concept_extraction"]["duration"]:
        print(f"2. Extração de Conceitos: {format_duration(timing_metrics['concept_extraction']['duration'])}")
    
    # 3. Geração de Roteiro
    if timing_metrics["script_generation"]["duration"]:
        print(f"3. Geração de Roteiro: {format_duration(timing_metrics['script_generation']['duration'])}")
    
    # 4. Divisão em Blocos / Modo de Processamento
    if timing_metrics["block_division"]["duration"]:
        mode_label = "Divisão em Blocos" if args.mode == 'blocks' else "Preparação (Modo Completo)"
        print(f"4. {mode_label}: {format_duration(timing_metrics['block_division']['duration'])}")
    
    # 5. Geração de Áudio (com estatísticas detalhadas)
    if timing_metrics["audio_generation"]["duration"]:
        print(f"5. Geração de Áudio: {format_duration(timing_metrics['audio_generation']['duration'])}")
        
        blocks_info = timing_metrics["audio_generation"]["blocks"]
        if blocks_info:
            total_blocks = len(blocks_info)
            successful_blocks = len([b for b in blocks_info if b.get("bytes", 0) > 0])
            total_block_time = sum(b["duration"] for b in blocks_info)
            avg_time = total_block_time / total_blocks if total_blocks > 0 else 0
            
            if args.mode == 'blocks':
                print(f"   - Blocos processados: {successful_blocks}/{total_blocks}")
                print(f"   - Tempo médio por bloco: {avg_time:.1f}s")
            else:
                print(f"   - Modo: Roteiro completo (1 bloco)")
                print(f"   - Tempo de processamento: {avg_time:.1f}s")
            
            # Estatísticas de retry
            blocks_with_retries = [b for b in blocks_info if b.get("retries", 1) > 1]
            if blocks_with_retries:
                total_retries = sum(b.get("retries", 1) for b in blocks_info)
                avg_retries = total_retries / total_blocks if total_blocks > 0 else 0
                print(f"   - Blocos que precisaram de retry: {len(blocks_with_retries)}/{total_blocks}")
                print(f"   - Média de tentativas por bloco: {avg_retries:.1f}")
                
                # Mostrar detalhes dos blocos que precisaram de múltiplas tentativas
                max_retries = max(b.get("retries", 1) for b in blocks_info)
                if max_retries > 1:
                    print(f"   - Máximo de tentativas em um bloco: {max_retries}")
            
            # Mostrar blocos com erro, se houver
            error_blocks = [b for b in blocks_info if "error" in b]
            if error_blocks:
                print(f"   - Blocos com erro: {len(error_blocks)}")
                for err_block in error_blocks:
                    print(f"     • Bloco {err_block['index']}: {err_block.get('retries', 0)} tentativas")
    
    # 6. Merge e Conversão MP3
    if timing_metrics["mp3_conversion"]["duration"]:
        conversion_label = "Merge e Conversão MP3" if args.mode == 'blocks' else "Conversão MP3"
        print(f"6. {conversion_label}: {format_duration(timing_metrics['mp3_conversion']['duration'])}")
    
    # Tempo Total
    if timing_metrics["total"]["duration"]:
        print(f"\n{'='*60}")
        print(f"TEMPO TOTAL: {format_duration(timing_metrics['total']['duration'])}")
        print(f"{'='*60}\n")

async def main():
    """Função principal para processamento de áudio"""
    # 5. Geração de Áudio
    print("\n[5/6] Iniciando geração paralela de áudio...")
    timing_metrics["audio_generation"]["start"] = time.time()
    
    # Processar blocos em paralelo (modifica os objetos in-place)
    await process_audio_parallel(script_blocks, num_workers=1)
    
    timing_metrics["audio_generation"]["end"] = time.time()
    timing_metrics["audio_generation"]["duration"] = timing_metrics["audio_generation"]["end"] - timing_metrics["audio_generation"]["start"]
    print(f"✓ Áudio gerado em {timing_metrics['audio_generation']['duration']:.2f}s")
    
    # 6. Merge e Conversão MP3
    print("\n[6/6] Convertendo para MP3...")
    timing_metrics["mp3_conversion"]["start"] = time.time()
    
    final_audio = merge_and_save_mp3(script_blocks, audio_output_path)
    
    timing_metrics["mp3_conversion"]["end"] = time.time()
    timing_metrics["mp3_conversion"]["duration"] = timing_metrics["mp3_conversion"]["end"] - timing_metrics["mp3_conversion"]["start"]
    print(f"✓ Conversão concluída em {timing_metrics['mp3_conversion']['duration']:.2f}s")
    
    # Finalizar timer total
    timing_metrics["total"]["end"] = time.time()
    timing_metrics["total"]["duration"] = timing_metrics["total"]["end"] - timing_metrics["total"]["start"]
    
    # Imprimir relatório final
    print_timing_report()
    
    print(f"\n✅ Processamento concluído!")
    print(f"📁 Arquivo final: {final_audio}")

# Executar processamento de áudio
if __name__ == "__main__":
    asyncio.run(main())
