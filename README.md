# Appraisal Encryption POC

This repository demonstrates a Proof of Concept (POC) for encrypting sensitive manager comments before storing them in the appraisal database.

The script uses **Fernet symmetric encryption** from the `cryptography` library.

## What this demonstrates

- Encrypt manager comments before storing them
- Store encrypted data in the database
- Decrypt the data when retrieving it
- Secure key handling using environment variables

## Install dependencies

pip install cryptography

## Generate encryption key

python3 -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"

## Set environment variable

export FERNET_KEY="your_generated_key_here"

## Run the script

python endecrypt.py

## Output Example

Saved review with ID: 1  
Decrypted review from DB:
Employee needs improvement in teamwork and deadline ownership.
