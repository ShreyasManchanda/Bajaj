# BFHL Node Hierarchy Analyzer

Full-stack OA submission using Python (FastAPI) + HTML/CSS/JS.

The API accepts an array of node relationships like `A->B`, validates input, builds hierarchy groups, detects cycles, and returns a structured response with summary metrics. The frontend provides a simple input form and renders the response in readable cards/tree blocks.

## Tech Stack

- Backend: FastAPI
- Frontend: Static HTML/CSS/JavaScript (served by FastAPI)
- Testing: pytest + FastAPI TestClient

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

## Submission Checklist

1. Update identity fields in `main.py` (`user_id`, `email_id`, `college_roll_number`).
2. Run tests and verify `POST /bfhl` manually once.
3. Deploy backend and verify CORS from another origin.
4. Submit:
   - Hosted API base URL
   - Hosted frontend URL
   - Public GitHub repository URL

## Deployment Placeholders

- Backend URL: `https://<your-backend-domain>`
- Frontend URL: `https://<your-frontend-domain>`
