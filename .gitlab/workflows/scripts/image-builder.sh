#!/bin/sh
set -euo pipefail

# This script builds a Docker image, pushes it to a registry,
# and creates an artifact for the universal scan stage.

# --- Variable Setup ---
# GitLab CI variables are passed automatically from the job's context.
REGISTRY_USER="${REGISTRY_USERNAME:-$CI_REGISTRY_USER}"
REGISTRY_PASS="${REGISTRY_PASSWORD:-$CI_REGISTRY_PASSWORD}"
REGISTRY_HOST_URL="${REGISTRY_HOST:-$CI_REGISTRY}"

if [ -z "$REGISTRY_USER" ] || [ -z "$REGISTRY_PASS" ]; then
  echo "ERROR: REGISTRY_USERNAME and REGISTRY_PASSWORD must be set." >&2
  exit 1
fi

# --- Tagging ---
IMAGE_TAG="${IMAGE_TAG:-$CI_COMMIT_SHORT_SHA}"
      
# --- Image Name ---
# The consuming job must provide TARGET_REGISTRY_REPOSITORY and TARGET_BUILD_CONTEXT.
if [ -z "$TARGET_REGISTRY_REPOSITORY" ] || [ -z "$TARGET_BUILD_CONTEXT" ]; then
  echo "ERROR: TARGET_REGISTRY_REPOSITORY and TARGET_BUILD_CONTEXT must be set." >&2
  exit 1
fi
FULL_IMAGE_NAME="${REGISTRY_HOST_URL}/${TARGET_REGISTRY_REPOSITORY}:${IMAGE_TAG}"

# --- Authenticate ---
echo "Logging into ${REGISTRY_HOST_URL}..."
echo "$REGISTRY_PASS" | docker login -u "$REGISTRY_USER" --password-stdin "$REGISTRY_HOST_URL"

# --- Build ---
echo "Building image: ${FULL_IMAGE_NAME}"
DOCKERFILE_PATH="${TARGET_DOCKERFILE_PATH:-Dockerfile}"
      
docker build --pull -t "${FULL_IMAGE_NAME}" -f "${TARGET_BUILD_CONTEXT}/${DOCKERFILE_PATH}" ${TARGET_BUILD_ARGS:-} "${TARGET_BUILD_CONTEXT}"
      
# --- Push ---
echo "Pushing image: ${FULL_IMAGE_NAME}"
docker push "${FULL_IMAGE_NAME}"

# --- Create Artifact for Universal Scan Stage ---
echo "Creating artifact for scan stage..."
IMAGE_NAME_SANITIZED=$(printf '%s' "$TARGET_REGISTRY_REPOSITORY" | tr '/' '_')
mkdir -p image_refs
# The universal scanner script will read this file to discover the image ref.
# We only pass the ref with the commit SHA to avoid duplicate scans.
echo "${REGISTRY_HOST_URL}/${TARGET_REGISTRY_REPOSITORY}:${CI_COMMIT_SHORT_SHA}" > "image_refs/${IMAGE_NAME_SANITIZED}.txt"

echo "Build script finished successfully."
