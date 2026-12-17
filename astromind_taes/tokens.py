"""cl100k_base from verified local ranks; never invokes a downloading loader."""
import base64
from functools import lru_cache
import hashlib
from pathlib import Path

import tiktoken

@lru_cache(maxsize=1)
def encoding():
    data = (Path(__file__).parent / "resources" / "cl100k_base.tiktoken").read_bytes()
    if hashlib.sha256(data).hexdigest() != "223921b76ee99bde995b7ff738513eef100fb51d18c93597a113bcffe865b2a7":
        raise ValueError("cl100k_base vocabulary checksum mismatch")
    ranks = {base64.b64decode(token): int(rank) for token, rank in (line.split() for line in data.splitlines())}
    return tiktoken.Encoding(name="cl100k_base", pat_str=r"'(?i:[sdmt]|ll|ve|re)|[^\r\n\p{L}\p{N}]?+\p{L}++|\p{N}{1,3}+| ?[^\s\p{L}\p{N}]++[\r\n]*+|\s++$|\s*[\r\n]|\s+(?!\S)|\s", mergeable_ranks=ranks,
                             special_tokens={"<|endoftext|>":100257,"<|fim_prefix|>":100258,"<|fim_middle|>":100259,"<|fim_suffix|>":100260,"<|endofprompt|>":100276})

def token_count(text: str) -> int:
    return len(encoding().encode(text, disallowed_special=()))
