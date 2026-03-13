#!/bin/sh
set -euo pipefail

# This script generates a child pipeline configuration to scan all images
# found in the 'image_refs' artifact from the build stage.

mkdir -p generated-config

# If scan is skipped, generate a no-op job.
if [ "${SKIP_SECURITY_SCAN:-}" = "true" ] || [ "${SKIP_SCAN:-}" = "true" ]; then
  echo "Security scan skipped by variable."
  cat << EOF > generated-config/security.yml
noop-scan:
  stage: scan
  script: echo 'Security scan skipped by variable.'
EOF
  exit 0
fi

# If no images were built, generate a no-op job.
if [ ! -d image_refs ] || ! ls image_refs/*.txt >/dev/null 2>&1; then
  echo "No built image references found. Skipping scan."
  cat << EOF > generated-config/security.yml
noop-scan:
  stage: scan
  script: echo 'No images to scan.'
EOF
  exit 0
fi

# This file will contain the dynamically generated scan jobs.
echo "stages: [scan]" > generated-config/security.yml

# Find all image references passed as artifacts from the build stage.
for ref_file in image_refs/*.txt; do
  while IFS= read -r ref; do
    [ -n "$ref" ] || continue
    
    # Only scan the image tagged with the commit SHA to avoid duplicates.
    case "$ref" in *:"$CI_COMMIT_SHORT_SHA") ;; *) continue ;; esac

    safe_name="$(printf '%s' "$ref" | tr '/:' '__')"
    ALLOW_FAILURE="true"
    [ "${STRICT_SECURITY_SCAN:-}" = "true" ] && ALLOW_FAILURE="false"

    echo "Generating scan job for $ref"
    
    # Generate the job config using a here-document.
    cat << EOF >> generated-config/security.yml

scan-${safe_name}:
  stage: scan
  image: 
    name: mirror.gcr.io/aquasec/trivy:latest
    entrypoint: [""]
  allow_failure: ${ALLOW_FAILURE}
  variables:
    IMAGE_REF: "${ref}"
    GIT_STRATEGY: none
  script:
    # Set credentials inside the script, as this is more reliable for child pipelines
    - |
      export TRIVY_USERNAME="\${REGISTRY_USERNAME:-\$CI_REGISTRY_USER}"
      export TRIVY_PASSWORD="\${REGISTRY_PASSWORD:-\$CI_REGISTRY_PASSWORD}"
      export TRIVY_AUTH_URL="\${REGISTRY_HOST:-\$CI_REGISTRY}"
    - echo "Scanning \$IMAGE_REF"
    - trivy image --format template --template "@/contrib/gitlab.tpl" --output "gl-container-scanning-report.json" "\$IMAGE_REF"
    - trivy image --exit-code 1 --ignore-unfixed --severity CRITICAL "\$IMAGE_REF"
  artifacts:
    when: always
    reports:
      container_scanning: gl-container-scanning-report.json
EOF
  done < "$ref_file"
done

echo "Scan generation finished."
