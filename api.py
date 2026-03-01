from flask import Flask, request, jsonify
import requests
import base64

app = Flask(__name__)

API_URL = "http://360appsstudio.com/api/deepai_app/neoxr/stablediff.php"

def upload_to_permanent_host(image_content):
    """
    Upload image to permanent hosting service
    Returns: Permanent URL or None if failed
    """
    try:
        # Try 0x0.st first (no API key needed, simplest)
        files = {'file': ('generated_image.png', image_content, 'image/png')}
        response = requests.post('https://0x0.st', files=files, timeout=30)
        
        if response.status_code == 200:
            return response.text.strip()
        
        # If 0x0.st fails, try FreeImage.Host
        image_base64 = base64.b64encode(image_content).decode('utf-8')
        upload_payload = {
            'key': '6d207e02198a847aa98d0a2a901485a5',
            'action': 'upload',
            'source': image_base64,
            'format': 'json'
        }
        
        upload_response = requests.post(
            'https://freeimage.host/api/1/upload',
            data=upload_payload,
            timeout=30
        )
        
        if upload_response.status_code == 200:
            data = upload_response.json()
            return data['image']['url']
            
    except Exception as e:
        print(f"Upload error: {e}")
    
    return None

@app.route("/", methods=["GET"])
def generate_image():
    prompt = request.args.get("prompt", "cat")

    payload = {
        "prompt": prompt,
        "model": "default",
        "orientation": "potrait",
        "isPremUser": "false"
    }

    headers = {
        "User-Agent": "okhttp/4.12.0",
        "Connection": "Keep-Alive",
        "Accept-Encoding": "gzip"
    }

    try:
        # Step 1: Generate image from original API
        response = requests.post(API_URL, data=payload, headers=headers, timeout=60)
        response.raise_for_status()
        
        # Parse the response
        data = response.json()
        
        if not data.get('status'):
            return jsonify({
                "owner": "Api owner By @AWNISHxRAJ",
                "prompt": prompt,
                "error": "API returned false status",
                "api_response": data
            }), 500
        
        # Step 2: Download the temporary image
        temp_image_url = data['data']['downloadUrl']
        image_response = requests.get(temp_image_url, timeout=60)
        image_response.raise_for_status()
        image_content = image_response.content
        
        # Step 3: Upload to permanent host
        permanent_url = upload_to_permanent_host(image_content)
        
        if permanent_url:
            return jsonify({
                "owner": "Api owner By @AWNISHxRAJ",
                "prompt": prompt,
                "status": "success",
                "original_api_data": data['data'],
                "permanent_image_url": permanent_url,
                "message": "Image generated and uploaded to permanent host"
            })
        else:
            return jsonify({
                "owner": "Api owner By @AWNISHxRAJ",
                "prompt": prompt,
                "status": "partial_success",
                "original_api_data": data['data'],
                "temporary_image_url": data['data']['downloadUrl'],
                "message": "Image generated but permanent upload failed. Using temporary URL.",
                "warning": "Temporary URL will expire"
            })

    except requests.exceptions.RequestException as e:
        return jsonify({
            "owner": "Api owner By @AWNISHxRAJ",
            "prompt": prompt,
            "error": f"Network error: {str(e)}"
        }), 500
        
    except KeyError as e:
        return jsonify({
            "owner": "Api owner By @AWNISHxRAJ",
            "prompt": prompt,
            "error": f"Invalid API response format: missing key {str(e)}"
        }), 500
        
    except Exception as e:
        return jsonify({
            "owner": "Api owner By @AWNISHxRAJ",
            "prompt": prompt,
            "error": str(e)
        }), 500

if __name__ == "__main__":
    app.run(debug=True, port=5000)