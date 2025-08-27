import pandas as pd
import requests
from PIL import Image
from io import BytesIO
import google.generativeai as genai
import json

API_KEY = "please insert your api key here"


EXCEL_FILE = "dresses.xlsx"
URL_COLUMN_NAME = "Image URL"

# Configure the Gemini client
genai.configure(api_key=API_KEY)


# --- 2. PROMPT ENGINEERING ---

PROMPT_TEMPLATE = """
As a fashion expert, analyze the image of the dress and identify the following attributes.
Respond ONLY with a single, valid JSON object. Do not include any other text or markdown formatting.

The attributes to extract are:
1. "neckline"
2. "silhouette"
3. "waistline"
4. "sleeves"

Use only the following standard terms for each attribute:
- For "neckline", choose one from: ["V-neck", "Sweetheart", "Crew", "Halter", "Square", "Off-shoulder", "Scoop", "Boat Neck"].
- For "silhouette", choose one from: ["A-line", "Mermaid", "Sheath", "Ball Gown", "Fit and Flare", "Empire"].
- For "waistline", choose one from: ["Natural", "Empire", "Drop Waist", "Basque"].
- For "sleeves", choose one from: ["Sleeveless", "Cap Sleeves", "Short Sleeves", "Long Sleeves", "Puff Sleeves", "Bell Sleeves"].

If an attribute is not clearly visible or identifiable, use the value "N/A".

Example response format:
{
  "neckline": "V-neck",
  "silhouette": "A-line",
  "waistline": "Natural",
  "sleeves": "Sleeveless"
}
"""

# 3. HELPER FUNCTIONS 

def load_urls_from_excel(file_path, column_name):
    """
    Reads an Excel file and extracts image URLs from a specified column by its header name.
    """
    try:
        # header=3 tells pandas that the 4th row contains the column titles
        df = pd.read_excel(file_path, header=3)
        
        if column_name not in df.columns:
            print(f"Error: Column '{column_name}' not found. Available columns: {list(df.columns)}")
            return []
        urls = df[column_name].dropna().tolist()
        print(f"Successfully loaded {len(urls)} URLs from the '{column_name}' column.")
        return urls
    except FileNotFoundError:
        print(f"Error: The file '{file_path}' was not found.")
        return []
    except Exception as e:
        print(f"An error occurred while reading the Excel file: {e}")
        return []

def get_fashion_attributes(image_url):
    """
    Downloads an image, sends it to the Gemini API, and extracts fashion attributes.
    """
    # First, check if the URL string is valid
    if not isinstance(image_url, str) or not image_url.startswith('http'):
        print(f"Skipping invalid URL entry: {image_url}")
        return None
        
    try:
        response = requests.get(image_url, timeout=15)
        response.raise_for_status()
        
        if 'image' not in response.headers.get('Content-Type', ''):
            print(f"Skipping URL (not an image): {image_url}")
            return None

        img = Image.open(BytesIO(response.content))
        
        
        model = genai.GenerativeModel('gemini-1.5-flash-latest')
        
        api_response = model.generate_content([PROMPT_TEMPLATE, img], stream=False)
        response_text = api_response.text.strip().replace("```json", "").replace("```", "")
        attributes = json.loads(response_text)
        return attributes

    except requests.exceptions.RequestException as e:
        print(f"Failed to download image {image_url}. Error: {e}")
        return None
    except json.JSONDecodeError:
        print(f"Failed to parse JSON from API response for {image_url}. Response was: {api_response.text}")
        return None
    except Exception as e:
        print(f"An unexpected error occurred for {image_url}. Error: {e}")
        return None
# --- 4. MAIN EXECUTION SCRIPT ---

if __name__ == "__main__":
    image_urls = load_urls_from_excel(EXCEL_FILE, URL_COLUMN_NAME)
    
    all_dress_data = []

    if image_urls:
        print("\nStarting fashion attribute extraction with Gemini API...")
        
        for url in image_urls:
            print(f"Processing: {url}")
            extracted_attributes = get_fashion_attributes(url)
            
            if extracted_attributes:
                extracted_attributes['image_url'] = url
                all_dress_data.append(extracted_attributes)
                print(f"  -> Success: {extracted_attributes}")
            else:
                print("  -> Failed to extract attributes.")

    if all_dress_data:
        df = pd.DataFrame(all_dress_data)
        final_columns = ['image_url', 'neckline', 'silhouette', 'waistline', 'sleeves']
        df = df[final_columns]

        df.to_csv("gemini_fashion_attributes.csv", index=False)
        df.to_json("gemini_fashion_attributes.json", orient="records", indent=4)

        print("\n--- Extraction Complete! ---")
        print("Data saved to 'gemini_fashion_attributes.csv' and 'gemini_fashion_attributes.json'")
        print("\n--- Final Data Preview ---")
        print(df.head())
    else:
        print("\nNo data was extracted. Please check your URLs and API key.")