# BFHL Node Hierarchy Analyzer

Name : Shreyas Manchanda
College: SRMIST KTR
Roll Number : RA2311003011185

Round 1 Bajaj Finserv Health Limited submission.
This app accepts node edges like `A->B`, validates them, builds hierarchy groups, detects cycles, and returns the required `/bfhl` JSON response.  
Frontend is included to test inputs quickly from browser.

## Stack
- FastAPI (Python)
- HTML/CSS/JavaScript
- pytest

## Approach

1. Validate each entry against `X->Y` (single uppercase letters) after trimming.
2. Track invalid entries, duplicate edges, and discard multi-parent edges (first parent wins).
3. Build connected components from accepted edges.
4. For each component:
   - choose root (node with no parent, else lexicographically smallest for pure cycles)
   - detect cycle
   - if acyclic, build nested tree and compute max depth
5. Build summary:
   - `total_trees`
   - `total_cycles`
   - `largest_tree_root` (depth tie-break by lexicographically smaller root)

## Time and Space Complexity

- Let `N` be number of input entries and `V`, `E` be accepted graph nodes/edges.
- Validation and normalization: `O(N)`
- Component discovery + cycle checks + tree/depth creation: `O(V + E)`
- Total: `O(N + V + E)` time, `O(V + E)` space

## Run Locally

```bash
python -m pip install -r requirements.txt
python -m uvicorn main:app --reload
```

Open: `http://127.0.0.1:8000`

## API Contract

Endpoint: `POST /bfhl`  
Content-Type: `application/json`

Request:

```json
{
  "data": ["A->B", "A->C", "B->D"]
}
```

Response fields:

- `user_id`
- `email_id`
- `college_roll_number`
- `hierarchies`
- `invalid_entries`
- `duplicate_edges`
- `summary`

## Test

```bash
python -m pytest -q
```
## Deployment

- Backend URL: `https://bajaj-n28s.onrender.com`
- Frontend URL: `https://bajaj-n28s.onrender.com`
