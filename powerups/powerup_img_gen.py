from openai import OpenAI
from rich import print
import dotenv
import base64
# Where the changes start: WEEWOO AI ALERT STARTS
import re
import sys
import unicodedata
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
# Where the changes end: WEEWOO AI FINISHED HUMAN NOW

dotenv.load_dotenv()
client = OpenAI()

def getFileName(jokerName):
    fileName = f"{jokerName.replace(" ", "-").lower()}.png"
    return fileName

# Where the changes start: WEEWOO AI ALERT STARTS
if len(sys.argv) > 1 and sys.argv[1] in {"stack1", "stack2", "stack3"}:
    stack = sys.argv[1]
    descriptions_path = Path(f"powerups/powerupswithdesc_{stack}.txt")
    output_dir = Path("powerups/powerupimgs")
    force_regenerate = len(sys.argv) > 2 and sys.argv[2] == "--restart"
    stack_start = {"stack1": 1, "stack2": 16, "stack3": 21}[stack]
    entries = []
    for line_number, line in enumerate(descriptions_path.read_text().splitlines(), start=1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        match = re.fullmatch(r"\[([^\]]+)\]\s+\[([^\]]+)\]", line.strip())
        if match is None:
            raise ValueError(f"Invalid description format at {descriptions_path}:{line_number}")
        entries.append((match.group(1), match.group(2)))

    filenames = [f"{stack_start + index}. {name}.png" for index, (name, _) in enumerate(entries)]
    if not entries:
        raise ValueError(f"No descriptions found in {descriptions_path}")
    if len(filenames) != len(set(filenames)):
        raise ValueError("Power-up names must produce unique icon filenames")

    output_dir.mkdir(parents=True, exist_ok=True)

    def generate_stack_icon(entry):
        name, description = entry
        filename = f"{stack_start + entries.index(entry)}. {name}.png"
        output_path = output_dir / filename
# Where the changes start: WEEWOO AI ALERT STARTS
        if output_path.exists() and not force_regenerate:
            return filename, "already exists"

        prompt = f"""
Create one original square icon illustration for a word-game power-up tile.
Match the existing project icon style in stack 3: bold, crisp 16-bit pixel art
with clearly visible block-shaped pixels, a large centered subject, thick dark
brown pixel outlines, chunky high-contrast shading, and a saturated electric
blue or complementary full-bleed background. Use vivid but controlled colors,
warm gold highlights, and only a few small pixel glints. Keep the same readable,
playful game-tile energy without making it campy: no goofy faces, loud mascots,
photorealism, painterly rendering, text labels, vignette, border, or transparency.
Avoid recognizable copyrighted characters or existing card art.
Illustration concept: {description}
"""
# Where the changes end: WEEWOO AI FINISHED HUMAN NOW
        response = client.images.generate(model="gpt-image-2.5-flare", prompt=prompt)
        image_base64 = response.data[0].b64_json
        if not image_base64:
            raise RuntimeError(f"Image service returned no PNG data for {name}")
        output_path.write_bytes(base64.b64decode(image_base64))
        return filename, "created"

    failures = []
    with ThreadPoolExecutor(max_workers=3) as executor:
        futures = {executor.submit(generate_stack_icon, entry): entry[0] for entry in entries}
        for future in as_completed(futures):
            name = futures[future]
            try:
                filename, result = future.result()
                print(f"{result}: {name} -> {output_dir / filename}")
            except Exception as error:
                failures.append((name, error))

    if failures:
        details = "; ".join(f"{name}: {error}" for name, error in failures)
        raise RuntimeError(f"Failed to generate {len(failures)} icon(s): {details}")
    raise SystemExit(0)
# Where the changes end: WEEWOO AI FINISHED HUMAN NOW

allJokers = open("powerups/powerupswithdesc.txt", "r")
count = 1
joker = allJokers.readline().strip("\n")
# Where the changes start: WEEWOO AI ALERT STARTS
while joker.startswith("#"):
    joker = allJokers.readline().strip("\n")
# Where the changes end: WEEWOO AI FINISHED HUMAN NOW
while joker:
    fileName = getFileName(joker)
    print(f"""[bold]
==============
[/bold][bold yellow]Joker No. {count}: {joker}
(image will be saved as {fileName})[/bold yellow]
--""",)
    chatgptMessage = f"""
Below is a brief description of the illustration that should appear on a square, Scrabble-like tile as part of a Balatro-Scrabble crossover game. 
The input will be in the following format: [Joker Name] [Description]
Please output nothing but the file as a PNG. The art style should be similar to the Balatro joker icons, but square. Do not keep the Joker imagery, as these will be called power-ups. Keep the vibrant colours and pixelated nature. It should be a 256x256 image with no metadata (minimum file size pls).
Do not apply a vignette or transparent background, the entire 256x256 should be filled.
There should be no copyrighted characters in the picture.
This is for a school project so nothing overly graphic or sexual, no violence or copyright.
{joker}
"""
    chatgptResponse = client.images.generate(model="gpt-image-2.5-flare",prompt=chatgptMessage)
    image_base64 = chatgptResponse.data[0].b64_json
    image_bytes = base64.b64decode(image_base64)
    with open(f"powerups/powerupimgs/{fileName}", "wb") as f:
        f.write(image_bytes)
    joker = allJokers.readline().strip()
# Where the changes start: WEEWOO AI ALERT STARTS
    while joker.startswith("#"):
        joker = allJokers.readline().strip()
# Where the changes end: WEEWOO AI FINISHED HUMAN NOW
    
    count += 1