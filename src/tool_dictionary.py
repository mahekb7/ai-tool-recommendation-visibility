"""Canonical AI-tool dictionary, ported from Appendix A.3 (Table A1) and A.3 Table A2
of the MSc dissertation (entity_alias_v2).

PORT NOTES (read before relying on this file)
- Patterns are transcribed from the dissertation appendix. In the printed table the
  alternation bar was rendered as a table character and some literal dots appear
  unescaped. Here every '.' that is meant to be literal (e.g. 'gpt-3.5', 'copy.ai',
  'flux.1') is escaped as '\\.'. This is an interpretation, not a copy of the
  original code, which is no longer available.
- Three entries (Make, Fireflies.ai, ResearchRabbit) have 'n/a' as their id in the
  appendix. They are given the ids 'make', 'fireflies_ai' and 'researchrabbit' here.
- Gate keywords come from Table A2. The size of the context window (CONTEXT_WINDOW)
  is NOT specified in the dissertation and is a choice made in this port.
"""
import re

CONTEXT_WINDOW = 120  # characters either side of a match; port choice, see note above

# (canonical_id, canonical_name, [patterns])
_ENTRIES = [
    ("chatgpt", "ChatGPT", [r"\bchatgpt\b"]),
    ("gpt_4", "GPT-4", [r"\bgpt[- ]?4(?:o)?\b"]),
    ("gpt_3_5", "GPT-3.5", [r"\bgpt[- ]?3(?:\.5)?\b"]),
    ("claude", "Claude", [r"\bclaude(?: ai)?\b"]),
    ("gemini", "Google Gemini", [r"\b(?:google )?gemini\b"]),
    ("bard", "Google Bard", [r"\b(?:google )?bard\b"]),
    ("grok", "Grok", [r"\bgrok(?: ai)?\b"]),
    ("microsoft_copilot", "Microsoft Copilot",
     [r"\b(?:microsoft |bing )?copilot\b", r"\bbing chat\b"]),
    ("perplexity", "Perplexity", [r"\bperplexity(?: ai)?\b"]),
    ("midjourney", "Midjourney", [r"\bmidjourney\b"]),
    ("stable_diffusion", "Stable Diffusion",
     [r"\bstable diffusion\b", r"\bsd(?:xl| 1\.5| 3)\b"]),
    ("dall_e", "DALL-E", [r"\bdall[ -]?e(?: 2| 3)?\b"]),
    ("adobe_firefly", "Adobe Firefly", [r"\b(?:adobe )?firefly\b"]),
    ("leonardo_ai", "Leonardo AI", [r"\bleonardo(?:\.ai| ai)\b"]),
    ("ideogram", "Ideogram", [r"\bideogram(?: ai)?\b"]),
    ("flux", "FLUX", [r"\bflux(?:\.1| schnell| dev| pro)?\b"]),
    ("runway", "Runway", [r"\brunway(?: ml)?\b"]),
    ("canva", "Canva", [r"\bcanva(?: magic (?:studio|write|design))?\b"]),
    ("jasper", "Jasper", [r"\bjasper(?: ai)?\b"]),
    ("copy_ai", "Copy.ai", [r"\bcopy\.ai\b"]),
    ("writesonic", "Writesonic", [r"\bwritesonic\b"]),
    ("grammarly", "Grammarly", [r"\bgrammarly\b"]),
    ("quillbot", "QuillBot", [r"\bquillbot\b"]),
    ("github_copilot", "GitHub Copilot", [r"\bgithub copilot\b"]),
    ("cursor", "Cursor", [r"\bcursor(?: ai)?\b"]),
    ("codeium", "Codeium", [r"\bcodeium\b"]),
    ("windsurf", "Windsurf", [r"\bwindsurf\b"]),
    ("tabnine", "Tabnine", [r"\btabnine\b"]),
    ("replit", "Replit", [r"\breplit(?: ai| ghostwriter)?\b"]),
    ("notion_ai", "Notion AI", [r"\bnotion ai\b"]),
    ("zapier", "Zapier", [r"\bzapier\b"]),
    ("make", "Make", [r"\bmake\.com\b"]),
    ("otter_ai", "Otter.ai", [r"\botter\.ai\b"]),
    ("fireflies_ai", "Fireflies.ai", [r"\bfireflies\.ai\b"]),
    ("descript", "Descript", [r"\bdescript\b"]),
    ("elevenlabs", "ElevenLabs", [r"\belevenlabs\b"]),
    ("synthesia", "Synthesia", [r"\bsynthesia\b"]),
    ("pictory", "Pictory", [r"\bpictory\b"]),
    ("lumen5", "Lumen5", [r"\blumen5\b"]),
    ("heygen", "HeyGen", [r"\bheygen\b"]),
    ("suno", "Suno", [r"\bsuno(?: ai)?\b"]),
    ("udio", "Udio", [r"\budio\b"]),
    ("deepl", "DeepL", [r"\bdeepl\b"]),
    ("elicit", "Elicit", [r"\belicit(?:\.org| ai)?\b"]),
    ("consensus", "Consensus", [r"\bconsensus(?:\.app| ai)?\b"]),
    ("scite", "Scite", [r"\bscite(?:\.ai)?\b"]),
    ("researchrabbit", "ResearchRabbit", [r"\bresearchrabbit\b"]),
    ("gamma", "Gamma", [r"\bgamma(?:\.app| ai)?\b"]),
    ("tome", "Tome", [r"\btome\.app\b", r"\btome ai\b"]),
    ("beautiful_ai", "Beautiful.ai", [r"\bbeautiful\.ai\b"]),
    ("hugging_face", "Hugging Face", [r"\bhugging ?face\b"]),
    ("llama", "Llama", [r"\bllama[- ]?[123]?\b"]),
    ("mistral", "Mistral", [r"\bmistral(?: ai)?\b", r"\bmixtral\b"]),
    ("gpt_neo", "GPT-Neo", [r"\bgpt[- ]neo\b"]),
    ("gpt_j", "GPT-J", [r"\bgpt[- ]j\b"]),
    ("gpt_2", "GPT-2", [r"\bgpt[- ]2\b"]),
    ("rwkv", "RWKV", [r"\brwkv\b"]),
    ("comfyui", "ComfyUI", [r"\bcomfyui\b"]),
    ("automatic1111", "AUTOMATIC1111", [r"\bautomatic ?1111\b"]),
]

# Table A2: gated entries and the context that must appear nearby.
GATES = {
    "flux": ["flux.1", "ai", "image", "model", "black forest"],
    "cursor": ["ai", "code editor", "ide", "coding", "developer"],
    "make": ["make.com", "automation", "workflow"],
    "consensus": ["consensus.app", "ai", "research tool", "search engine", "academic"],
    "gamma": ["gamma.app", "ai", "presentation", "slides"],
    "tome": ["tome.app", "ai", "presentation", "slides"],
}

TOOLS = {
    tool_id: {
        "name": name,
        "patterns": [re.compile(p, re.IGNORECASE) for p in patterns],
    }
    for tool_id, name, patterns in _ENTRIES
}

assert len(TOOLS) == 59, "The dissertation reports 59 canonical entries"
