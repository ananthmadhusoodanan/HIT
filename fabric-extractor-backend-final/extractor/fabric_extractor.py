import cv2
import numpy as np
import json
import re
from typing import Dict
import google.generativeai as genai
from PIL import Image
import io
import base64
import os

class FabricExtractor:

    def __init__(self, api_key: str):
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-2.5-flash')

    def preprocess(self, img_path: str) -> str:
        img = cv2.imread(img_path)
        if img is None:
            raise ValueError(f"Cannot read: {img_path}")

        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        mask = cv2.inRange(hsv, np.array([0,0,180]), np.array([180,40,255]))

        kernel = np.ones((10,10), np.uint8)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel, iterations=2)
        cnts, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        if cnts:
            x,y,w,h = cv2.boundingRect(max(cnts, key=cv2.contourArea))
            pad = 15
            img = img[max(0,y-pad):y+h+pad, max(0,x-pad):x+w+pad]

        lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)
        l,a,b = cv2.split(lab)
        l = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8)).apply(l)
        img = cv2.cvtColor(cv2.merge([l,a,b]), cv2.COLOR_LAB2BGR)

        sharp = np.array([[-1,-1,-1],[-1,9,-1],[-1,-1,-1]])
        img = cv2.filter2D(img,-1,sharp)

        out = re.sub(r"(\.\w+)$", r"_processed\1", img_path)
        cv2.imwrite(out, img)
        return out

    def extract(self, img_path: str) -> Dict:
        processed = self.preprocess(img_path)
        img = Image.open(processed)

        prompt = """Extract all data from this fabric label. Return ONLY JSON:
serial_no, width_in, gsm, composition, cotton_percent, poly_percent,
collection, design, shade, brand, care_symbols
Use null if missing. Numbers must be numbers. care_symbols = array of strings.
"""

        try:
            response = self.model.generate_content([prompt, img])
            text = response.text
        except Exception:
            # fallback using base64 if PIL upload fails
            with open(processed, "rb") as f:
                b64 = base64.b64encode(f.read()).decode()
            payload = {"image": {"bytesBase64": b64}}
            response = self.model.generate_content([prompt, payload])
            text = response.text if hasattr(response,"text") else str(response)

        match = re.search(r"\{[\s\S]*\}", text)
        if not match:
            return {"error":"Model returned no JSON","raw":text}

        try:
            data = json.loads(match.group())
        except Exception:
            return {"error":"JSON parse error","snippet":match.group()}

        json_path = re.sub(r"(\.\w+)$",".json", processed)
        with open(json_path,"w",encoding="utf-8") as f:
            json.dump(data,f,indent=2,ensure_ascii=False)

        return data
