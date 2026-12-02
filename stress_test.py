import concurrent.futures
import sys
import time
import requests

ENDPOINT = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000/analyze_img"
REQUEST_COUNT = 30
SAMPLE_IMAGE_URL = "https://upload.wikimedia.org/wikipedia/commons/thumb/3/3a/Pedestrians_in_Tokyo.jpg/800px-Pedestrians_in_Tokyo.jpg"


def send_request(idx: int):
    start = time.time()
    resp = requests.post(ENDPOINT, json={"url": SAMPLE_IMAGE_URL}, timeout=60)
    elapsed = time.time() - start
    return idx, resp.status_code, round(elapsed, 2), resp.json()


if __name__ == "__main__":
    print(f"Wysyłanie {REQUEST_COUNT} równoległych żądań do: {ENDPOINT}\n")
    t0 = time.time()

    with concurrent.futures.ThreadPoolExecutor(max_workers=REQUEST_COUNT) as executor:
        futures = [executor.submit(send_request, i) for i in range(1, REQUEST_COUNT + 1)]
        for future in concurrent.futures.as_completed(futures):
            idx, status, elapsed, body = future.result()
            print(f"Żądanie #{idx:02d} | Status: {status} | Czas: {elapsed}s | Odpowiedź: {body}")

    print(f"\nCałkowity czas dla {REQUEST_COUNT} żądań: {round(time.time() - t0, 2)}s")