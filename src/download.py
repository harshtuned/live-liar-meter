"""Download the text-only parts of Werewolf-Among-Us into data/raw/.

Videos and video features are skipped on purpose: the project is text only
(SPEC.md, "Not in scope").
"""
from pathlib import Path

from huggingface_hub import snapshot_download

REPO_ID = "bolinlai/Werewolf-Among-Us"
# The dataset version every result was computed on. Without it, an update by
# the authors would silently change the numbers.
REVISION = "4bca742d186b788aba9f252e967e97665b23f8d7"
RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"

# Only these patterns are fetched. The split JSONs hold the dialogue and roles;
# the rest is kept for reference (README, vote files, URLs).
ALLOW = [
    "README.md",
    "*/split/*.json",
    "*/transcripts/*.txt",
    "*/vote_outcome*/*.json",
    "*/game_timestamp/*.txt",
    "Youtube/youtube_urls_released.json",
]
IGNORE = ["*/videos/*", "*.zip", "*.mp4"]


def main():
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    path = snapshot_download(
        repo_id=REPO_ID,
        repo_type="dataset",
        revision=REVISION,
        local_dir=str(RAW_DIR),
        allow_patterns=ALLOW,
        ignore_patterns=IGNORE,
    )
    print(f"Downloaded text files to {path}")


if __name__ == "__main__":
    main()
