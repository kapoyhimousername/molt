"""Joins style.css, markup.html and logic.js into one Design Component page. Usage: python build.py OUT.html"""
import sys
from pathlib import Path

HERE = Path(__file__).parent
FONTS = "https://fonts.googleapis.com/css2?family=Google+Sans+Flex:opsz,wdth,wght@8..144,85..115,300..750&family=Google+Sans+Code:wght@400..600&display=swap"
PROPS = ('{"startTheme":{"editor":"enum","options":["dark","light"],"default":"dark"},'
         '"startScreen":{"editor":"enum","options":["device","apps","tweaks","repair","undo","setup"],"default":"device"},'
         '"logOpen":{"editor":"boolean","default":false},"$preview":{"width":1440,"height":900}}')


def part(name):
    return (HERE / name).read_text(encoding="utf-8").strip()


page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Molt for Windows</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="stylesheet" href="{FONTS}">
<style>
{part("style.css")}
</style>
</helmet>
{part("markup.html")}
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{PROPS}'>
{part("logic.js")}
</script>
</body>
</html>
"""
Path(sys.argv[1]).write_text(page, encoding="utf-8")
print(sys.argv[1], len(page))
