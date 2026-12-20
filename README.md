# Piazza

A topic-based discussion API developed for the Advanced Cloud Computing module at Birkbeck.

The application uses FastAPI, SQLAlchemy, SQLite, Pydantic and JWT authentication.

## Local setup

Requirements:
- Python 3.13
- Git

Create and activate a virtual environment:

python -m venv .venv
.\.venv\Scripts\Activate.ps1

Install dependencies:

python -m pip install -r requirements.txt

Generate a private JWT signing secret in PowerShell:

$env:JWT_SECRET = python -c "import secrets; print(secrets.token_hex(32))"

Start the application:

python -m uvicorn main:app --port 8000

The local database is piazza.db. Tables are created automatically when the application starts.

API documentation: http://127.0.0.1:8000/docs

Health endpoint: http://127.0.0.1:8000/health

## API endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | /auth/register | Register a user |
| POST | /auth/login | Log in and obtain a JWT |
| POST | /posts | Create a post |
| GET | /posts | Retrieve and filter posts |
| GET | /posts/{post_id} | Retrieve an individual post |
| PUT | /posts/{post_id}/reaction | Like or dislike a post |
| POST | /posts/{post_id}/comments | Add a comment |
| GET | /topics/{topic}/most-active | Retrieve the most-active live post |
| GET | /health | Check application health |

### Request examples

Registration and login:

{"email": "olga@example.com", "password": "example-password"}

Successful registration returns the user ID and email.
Successful login returns access_token and token_type.

Protected endpoints require the Authorization header:

Authorization: Bearer YOUR_ACCESS_TOKEN

Post creation:

{"title": "Cloud computing", "body": "Docker discussion", "topics": ["Tech"], "expires_at": "2027-06-01T12:00:00Z"}

Use an expiry timestamp in the future with an explicit timezone.

Valid topics: Politics, Health, Sport and Tech.

Post responses include ID, author, title, body, topics, creation and expiry timestamps, status, reaction counts and comments.

Example filters:

GET /posts?topic=Tech&status=Live
GET /posts?status=Expired

Reaction:

{"value": "like"}

Reaction responses contain like_count and dislike_count.

Comment:

{"body": "Example comment"}

Comment responses contain ID, author, body and creation timestamp.

The most-active endpoint returns a list containing zero or one live post.

### Error responses

| Code | Meaning |
|---|---|
| 401 | Authentication failure |
| 403 | Self-reaction not permitted |
| 404 | Post not found |
| 409 | Duplicate registration or expired post interaction |
| 422 | Invalid request data |

## Automated testing

Run all tests:

python -m pytest -v

The tests use temporary SQLite databases and do not require a running server or cloud resources.

Test coverage is documented in test-matrix.md.
Test output is stored in evidence/03-testing/.

## Docker

Requirements: Docker Desktop or Docker Engine.

Build the application:

docker build -t piazza:1.0.1 .

Alternatively, pull the published image:

docker pull awesomeisawesome/piazza:1.0.1

Copy .env.example to .env and replace the JWT_SECRET placeholder with a privately generated random secret containing at least 32 characters.

The Docker database location is /data/piazza.db.

Create a volume:

docker volume create piazza-data

Run locally:

docker run -d --name piazza-local --env-file .env -p 127.0.0.1:8000:8000 -v piazza-data:/data awesomeisawesome/piazza:1.0.1

Verify:

curl http://127.0.0.1:8000/health

Stop the container:

docker stop piazza-local

Database files and real secrets are excluded from the image and Git repository.

## GCP VM deployment

Connect to the Ubuntu teaching VM through SSH.

Pull version 1.0.0:

sudo docker pull awesomeisawesome/piazza:1.0.0

Create a private runtime .env file containing DATABASE_URL and JWT_SECRET, using .env.example as a reference.

Create a persistent volume and run the container:

sudo docker volume create piazza-data

sudo docker run -d --name piazza-vm --env-file .env -p 8000:8000 -v piazza-data:/data awesomeisawesome/piazza:1.0.0

Allow TCP port 8000 through the GCP firewall for the VM and authorised test source address only.

Verify from outside the VM:

curl http://VM_EXTERNAL_IP:8000/health

Stop the container and remove the temporary firewall rule when finished.

## Kubernetes deployment

Requirements: GCP project with GKE enabled, Google Cloud CLI and kubectl.

Create a temporary zonal cluster:

gcloud container clusters create piazza-cluster --zone us-central1-a --num-nodes=1 --machine-type=e2-standard-2 --disk-size=30 --enable-ip-alias

Connect:

gcloud container clusters get-credentials piazza-cluster --zone us-central1-a

Create the JWT secret privately:

kubectl create secret generic piazza-secret --from-literal=JWT_SECRET="$(python3 -c 'import secrets; print(secrets.token_hex(32))')"

Apply the deployment, ConfigMap and PVC:

kubectl apply -f k8s/piazza.yaml

Restrict access to the current Cloud Shell public IP:

SHELL_IP=$(curl -4 -s https://api.ipify.org)

kubectl patch --local -f k8s/service.yaml --type merge -p "{\"spec\":{\"loadBalancerSourceRanges\":[\"${SHELL_IP}/32\"]}}" -o yaml | kubectl apply -f -

Check deployment status:

kubectl get pods,services,pvc

Find the external Service IP and access /health.

Create a user, log in and create a post using the deployed API.

Delete only the application Pod to verify persistence:

kubectl delete pod -l app=piazza

kubectl rollout status deployment/piazza

Retrieve the original post using its ID.

Update the application:

kubectl set image deployment/piazza piazza=awesomeisawesome/piazza:1.0.1

kubectl rollout status deployment/piazza

Verify the new API version through /openapi.json and retrieve the original post again.

## Kubernetes cleanup

After collecting evidence:

kubectl delete service piazza-service
kubectl delete deployment piazza
kubectl delete pvc piazza-pvc
kubectl delete configmap piazza-config
kubectl delete secret piazza-secret

gcloud container clusters delete piazza-cluster --zone us-central1-a

Deleting the PVC removes the demonstration database.

## Published images

awesomeisawesome/piazza:1.0.0
awesomeisawesome/piazza:1.0.1

Docker Hub:
https://hub.docker.com/r/awesomeisawesome/piazza

## Development and evidence

development-log.md records the development milestones.

test-matrix.md maps the coursework requirements to automated tests.

The evidence directory contains testing and deployment results.

The implementation follows the ACC teaching materials and GitHub repository, with adaptations for the Piazza requirements and acknowledged AI assistance.

https://github.com/warestack/cc