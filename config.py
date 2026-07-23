"""Configuration and constants for HealthCheck automation."""

# Server URLs mapping
SERVER_URLS = {
    "1": "https://mmstg.ipsosinteractive.com/SPSSMR/DimensionNet/",
    "2": "https://mm.ipsosinteractive.com/SPSSMR/DimensionNet/",
    "3": "https://eustgmm.ipsosinteractive.com/spssmr/dimensionnet/",
    "4": "https://eumm.ipsosinteractive.com/SPSSMR/DimensionNet/",
    "5": "https://dstgmm.ipsosinteractive.com/SPSSMR/DimensionNet/",
    "6": "https://dwebmm.ipsosinteractive.com/SPSSMR/DimensionNet/",
    "7": "https://tstgmm.ipsosinteractive.com/SPSSMR/DimensionNet/",
    "8": "https://twebmm.ipsosinteractive.com/SPSSMR/DimensionNet/",
    "9": "https://stgacc751.ipsosinteractive.com/SPSSMR/DimensionNet/",
    "10": "https://online751-prod.ipsosinteractive.com/SPSSMR/DimensionNet/"
}

# Server names mapping
SERVER_NAMES = {
    "1": "Global MM Prod Staging",
    "2": "Global MM Prod Production",
    "3": "MM EU Prod Staging",
    "4": "MM EU Prod Production",
    "5": "MM Dev Staging",
    "6": "MM Dev Production",
    "7": "MM Test Staging",
    "8": "MM Test Production",
    "9": "Global Online Prod Staging (no CATI)",
    "10": "Global Online Prod Production (no CATI)"
}

# CATI Server URLs mapping (for Phone Participants testing before web survey)
CATI_SERVER_URLS = {
    "2": "https://mm-cati.ipsosinteractive.com/SPSSMR/DimensionNet",
    "4": "https://eumm-cati.ipsosinteractive.com/spssmr/dimensionnet"
}

# Username mapping
USERNAME_MAP = {
    "1": "ipsosgroup\\nikolay.nikolov",
    "2": "ipsosgroup\\Mariyan.Enchev",
    "3": "ipsosgroup\\Kdinko01",
    "4": "ipsosgroup\\Ieseno01"
}

# Username display names
USERNAME_NAMES = {
    "1": "Nikec",
    "2": "Max",
    "3": "KrasiTest",
    "4": "Ivaylo"
}

# Default prefix for file renaming
DEFAULT_PREFIX = "TestEvent"

# Default sample file name
SAMPLE_FILE_NAME = "TestSample_UPLOAD.txt"
