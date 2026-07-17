import mechanicalsoup
import re
from fastapi import FastAPI
import uvicorn
import os

app = FastAPI()

def get_meters():
    browser = mechanicalsoup.StatefulBrowser()

    # Go to login page and submit login details
    browser.open("https://ovggm.gomezgroupmetering.com/login")
    browser.select_form('.form-signin')
    browser["user"] = os.environ.get('GOMEZ_USER')
    browser["password"] = os.environ.get('GOMEZ_PASSWORD')
    resp = browser.submit_selected()

    # Navigate to relevant page
    browser.open("https://ovggm.gomezgroupmetering.com/menuContadoresAbonado")

    # Required data is hardcoded inside a javascript funcion.
    script = browser.page.find(
        "script",
        string=lambda s: s and "datatable.rows.add" in s
    ).string

    m = re.search(
        r"datatable\.rows\.add\s*\(\s*(\[\s*\{.*?\}\s*\])\s*\)",
        script,
        re.DOTALL,
    )

    if not m:
        raise RuntimeError("Could not find datatable object.")

    obj_text = m.group(1)

    # Extract all key: 'value' pairs
    pairs = re.findall(
        r"(\w+)\s*:\s*'((?:\\'|[^'])*)'",
        obj_text
    )

    data = dict(pairs)
    return data

@app.get("/meters")
def meters():
    return get_meters()


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8080)

#print(json.dumps(data, indent=4, ensure_ascii=False))

