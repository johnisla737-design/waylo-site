# Video pipeline (backup)

Scripts used to make the whiteboard / podcast character videos.

Restore into a working folder, then:

1. `pip install kokoro-onnx soundfile`
2. Download the voice model into `kokoro/`:
   - `https://huggingface.co/fastrtc/kokoro-onnx/resolve/main/kokoro-v1.0.onnx`
   - `https://huggingface.co/fastrtc/kokoro-onnx/resolve/main/voices-v1.0.bin`
3. Copy `photos/*` folders next to the scripts (paths are referenced as `buffett_dl/...`, `cc_dl/...`).
4. Build an episode: `python3 make_episode.py episodes/<name>.json` → writes `<name>.mp4`.
