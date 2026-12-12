import json

BOOKS = {"17": {"id":17, "title":"Blue Sea"}}

def answer(status, data):
    return {"statusCode":status, "headers":{"content-type":"application/json",
            "cache-control":"no-store"}, "body":json.dumps(data, ensure_ascii=False)}

def lambda_handler(event, context):
    method = event.get("requestContext", {}).get("http", {}).get("method")
    if method != "GET":
        result = answer(405, {"error":"GET only"})
        result["headers"]["allow"] = "GET"
        return result
    key = (event.get("pathParameters") or {}).get("id")
    if not isinstance(key, str) or not key.isascii() or not key.isdigit() or len(key) > 8:
        return answer(400, {"error":"invalid id"})
    if key not in BOOKS:
        return answer(404, {"error":"unknown book"})
    return answer(200, BOOKS[key])
