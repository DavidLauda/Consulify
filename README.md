# 🌼 Consulify

**A local AI demo that turns a face photo and a short questionnaire into an explainable skincare routine.**

Take a photo or upload one, explore what three YOLO11 models predict, and see why the app recommends or filters out a product. Consulify runs on your computer. The three trained model files are included, and inference runs on CPU.

[Run the demo](#quick-start) · [How it works](#how-it-works) · [Models and datasets](#models-and-datasets) · [Run the tests](#run-the-tests)

![Consulify home screen with camera and file upload options](docs/consulify-preview.webp)

## Quick start

On Windows, open PowerShell with Git and Python 3.12 installed. Check that
`python --version` reports Python 3.12 before creating the virtual environment.

```powershell
git clone https://github.com/DavidLauda/Consulify.git
cd Consulify
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-models.txt
.\.venv\Scripts\python.exe -m streamlit run app/app.py --server.port 8502
```

Open [http://127.0.0.1:8502](http://127.0.0.1:8502/) while the server is running. The interface is in Indonesian.

1. In the mode menu at the top right, select **Model lokal** and click **Terapkan**.
2. Click **Ambil foto** to use your camera or **Pilih foto** to upload a JPG or PNG up to 10 MB.
3. Click **Lanjut**, answer the questionnaire, and select **Analisis**. Expand **Lihat foto dan detail analisis** to inspect the predictions. Click a product card to see its selection reason, sources, and eligible alternatives.

The app starts in **Simulasi** mode. To try a repeatable scenario such as **Jerawat level tinggi**, keep that mode selected. It uses fixed analysis values and still runs the real recommendation rules against the catalog. If you only need simulation, install `requirements.txt` instead.

## How it works

1. **Check the photo.** Consulify checks its dimensions and brightness before analysis.
2. **Run the models.** The local pipeline counts acne lesions, predicts a skin type, and measures the portion of the photo covered by predicted pigmentation masks.
3. **Filter the catalog.** The rule engine uses the skin type from the questionnaire alongside the acne and pigmentation results. It checks product metadata and ingredients against the user's profile, including pregnancy, breastfeeding, sensitivity, and reported allergies.
4. **Explain the result.** The app can show a cleanser, an optional treatment, a moisturizer, and a sunscreen. Product details show why an item was selected and link to its ingredient list and BPOM registration record.

## Models and datasets

| Bundled checkpoint | Model | Training dataset | Output |
| --- | --- | --- | --- |
| `acne.pt` | YOLO11n detection | [ACNE04](https://huggingface.co/datasets/Layered-Labs/ACNE04) | Bounding boxes, lesion count, and a project-defined level |
| `skin_type.pt` | YOLO11n classification | [Oily, Dry and Normal Skin Types](https://www.kaggle.com/datasets/shakyadissanayake/oily-dry-and-normal-skin-types-dataset) | Dry, normal, or oily, with a confidence score |
| `pigmentation.pt` | YOLO11n segmentation | `skin_care` | Pigmentation mask overlay and percentage of the full image |

The [checkpoint notes](app/models/README.md) list the recorded validation metrics. Confidence thresholds and acne levels are defined in [model_config.json](app/model_config.json).

## Catalog, privacy, and limitations

- **Product sources.** The December 18, 2026 catalog snapshot contains 52 products, of which 51 passed the stored metadata checks. The app reads that snapshot. Per-product links let reviewers check the current BPOM record and the ingredient list published by the brand or retailer. See the [catalog and rule documentation](RULES_AND_SOURCES.md).
- **Privacy.** In the local demo, face photos are processed in the Streamlit session's memory. The application does not write them to disk or upload them to an external service.
- **Academic scope.** The photo checks cover size and brightness. The questionnaire covers combination skin, which is outside the classifier's three labels. The acne levels and pigmentation thresholds are project settings without clinical validation. Use the results as general skincare information. A product passing the filters carries no guarantee of individual suitability.

## Run the tests

From the repository root, after installing either requirements file:

```powershell
.\.venv\Scripts\python.exe -m unittest app.test_rules app.test_catalog qa.test_pipeline
```

These tests cover the rule engine, catalog integration, and pipeline behavior. The [QA notes](qa/REPORT_JALUR_C.md) describe earlier browser checks using synthetic images.

## Repository guide

| Location | Purpose |
| --- | --- |
| [app/app.py](app/app.py) and [app/art](app/art) | Streamlit host and the browser interface |
| [app/pipeline.py](app/pipeline.py) and [app/models](app/models) | Local inference and bundled checkpoints |
| [app/rules.py](app/rules.py) | Product filters, ranking, and explanations |
| [app/products.csv](app/products.csv) and [evidence](evidence) | Product catalog and source records |
