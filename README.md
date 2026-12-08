# AI Route Search: Search Algorithms, OCR and a Local LLM

A Python command-line application, developed as a group project for the Artificial Intelligence course (Computer Engineering, ESTGV / Polytechnic Institute of Viseu, 2025/26). It finds routes between 18 Portuguese cities with four classic search algorithms, "logs in" by reading a vehicle licence plate from an image, and asks a local LLM for tourist attractions along the route.

## What it does

- **Route search** on a weighted, undirected road graph of Portuguese cities (edge weights in km), with step-by-step output of every node expansion.
- **Licence-plate OCR login**: reads a plate from an image with [fast-alpr](https://github.com/ankandrew/fast-alpr) (YOLOv9 plate detector + specialised OCR), picks the detection with the highest confidence and formats it as `XX-XX-XX`. A demo plate is available if no image is provided.
- **Tourist information from a local LLM**: asks `llama3` through [Ollama](https://ollama.com) for the top three attractions of each city on the route, with a built-in static fallback for all 18 cities when Ollama is not running.

## Search algorithms

| Algorithm | Type | Optimal |
|---|---|---|
| Uniform Cost Search | Uninformed | Yes |
| Depth-Limited Search (configurable limit) | Uninformed | No |
| Greedy Best-First Search | Informed (heuristic) | No |
| A* | Informed (heuristic) | Yes, with an admissible heuristic |

The heuristic is the straight-line distance from each city to Faro.

### Results: Porto to Faro

| Algorithm | Route | Distance | Nodes expanded |
|---|---|---|---|
| Uniform Cost | Porto, Aveiro, Leiria, Santarém, Évora, Beja, Faro | 600 km | 18 |
| A* | Porto, Aveiro, Leiria, Santarém, Évora, Beja, Faro | 600 km | 16 |
| Greedy | Porto, Viseu, Coimbra, Leiria, Lisboa, Faro | 724 km | 6 |
| Depth-Limited (limit 10) | Porto, Aveiro, Viseu, Coimbra, Leiria, Lisboa, Santarém, Évora, Setúbal, Beja, Faro | 1047 km | 14 |

Uniform Cost and A* find the optimal route, and A* does it with fewer expansions. Greedy is fast but is pulled towards Lisbon because it ignores the cost already travelled. Depth-Limited Search has no notion of route quality, so its result depends on the depth limit and on the order in which neighbours are expanded.

## Getting started

```bash
pip install -r requirements.txt
python main.py
```

fast-alpr downloads its models (about 50 MB) on the first run and caches them locally.

To use the LLM, install [Ollama](https://ollama.com), then:

```bash
ollama pull llama3
```

The app talks to `http://localhost:11434/api/generate` with a 30-second timeout. If Ollama is unavailable it uses the static data and tells you so.

## Project structure

```
main.py            # graph, search algorithms, OCR login, LLM integration and CLI
requirements.txt   # fast-alpr, requests
```

## Notes and limitations

- The OCR step originally used EasyOCR. It was replaced by fast-alpr because a generic OCR confused plates of different vehicles in the same image and mixed up similar characters such as Z/2 and O/0.
- The heuristic is the distance to Faro only, so Greedy and A* are only guaranteed to behave as described when Faro is the destination. For other destinations a per-destination heuristic would be needed.
- The login only reads and formats a plate. There is no user database behind it.
- Everything lives in one file. Splitting it into modules (graph, algorithms, OCR, LLM) is a natural next step.
