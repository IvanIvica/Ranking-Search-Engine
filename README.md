# Ranking Search Engine Prototype

**A lightweight FastAPI-based TF-IDF search engine with phrase search, persistent inverted index, and live document updates.**

---

## Table of Contents

- [Overview](#overview)  
- [Features](#features)  
- [Project Structure](#project-structure)  
- [Setup](#setup)  
- [Usage](#usage)  
  - [Building the Index](#building-the-index)  
  - [Querying via CLI](#querying-via-cli)  
  - [Running the API](#running-the-api)  
  - [Adding Documents via API](#adding-documents-via-api)  
- [Data](#data)  
- [Docker Usage](#docker-usage)  
- [License](#license)  

---

## Overview

This project implements a simple text search engine in Python. It uses **TF·IDF ranking** to rank documents for queries, supports **phrase search**, and provides a **FastAPI REST API** for dynamic indexing and querying.  

It is ideal for small corpora or as a prototype for educational purposes.

---

## Features

- Build inverted index from a directory of text documents  
- TF·IDF-based document ranking  
- Exact **phrase search** support  
- Optional **stopword removal** and **stemming** using NLTK  
- Save/load index to/from JSON for persistence  
- FastAPI API with endpoints to query and add documents dynamically  
- Dockerized for easy deployment  

---


## Setup

1. Clone the repository:

```bash
git clone https://github.com/<your-username>/<repo-name>.git
cd <repo-name>

