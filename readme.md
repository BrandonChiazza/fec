# Setup

* Create a db and update configurations.
* Some files will need an API key. Search the file and fill in. (TODO: setup .env config)
* create a venv and pip install the requirements.txt

# Running
* Run the ingest_candidates and ingest_committees commands.
* Download the most recent bulk export from fec site, then run import_bulk_filings with the file as a parameter
* Finally run ingest_raw_filings to download all filings data

# Dashboard
* A json file containing a sample dashboard is available and can be imported into grafana. Will likely need some configuration changes to work properly.

# Notes
There are a couple ways to access the data:
* The API (rate limited, delayed data)
* Bulk downloads (no rate limi, no data delay)

For bulk downloads, this library is very helpful: [fecfile](https://github.com/esonderegger/fecfile)
