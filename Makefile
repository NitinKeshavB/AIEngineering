GCP_PROJECT_ID=$(shell gcloud config get-value project)
REGION=us-central1
REPO_NAME=financial-agent-repo-nk
IMAGE_NAME=financial-agent-image
IMAGE_URI=$(REGION)-docker.pkg.dev/$(GCP_PROJECT_ID)/$(REPO_NAME)/$(IMAGE_NAME):latest
NAMESPACE=prod

auth:
	gcloud auth login

build:
	docker buildx build --platform=linux/amd64 -f Dockerfile -t $(IMAGE_NAME) --load . 

tag:
	docker tag $(IMAGE_NAME) $(IMAGE_URI)

push:
	docker push $(IMAGE_URI)

create-namespace:
	kubectl get namespace $(NAMESPACE) || kubectl create namespace $(NAMESPACE)

create-secret:
	kubectl -n $(NAMESPACE) delete secret app-secrets --ignore-not-found
	kubectl -n $(NAMESPACE) create secret generic app-secrets --from-env-file=.env

deploy:
	kubectl apply -f k8s/deployment.yaml

service:
	kubectl apply -f k8s/service.yaml

restart:
	kubectl -n $(NAMESPACE) rollout restart deployment/financial-agent-api

status:
	kubectl -n $(NAMESPACE) get pods
	kubectl -n $(NAMESPACE) get service financial-agent-api-service

shutdown:
	kubectl -n $(NAMESPACE) delete deployment financial-agent-api --ignore-not-found
	kubectl -n $(NAMESPACE) delete service financial-agent-api-service --ignore-not-found	

# Just run all the commands above sequentially with make all, excluding shutdown
# all: auth test build tag push create-secret deploy restart status
all: auth build tag push create-secret deploy restart status

# This declares each keyword as an executable command, not a file name.
.PHONY: auth build tag push create-namespace create-secret deploy restart status all shutdown