{{/*
Expand the name of the chart.
*/}}
{{- define "russ-metamentor-chart.name" -}}
{{- default .Chart.Name .Values.nameOverride | trunc 63 | trimSuffix "-" }}
{{- end }}

{{/*
Create a default fully qualified app name.
We truncate at 63 chars because some Kubernetes name fields are limited to this (by the DNS naming spec).
If release name contains chart name it will be used as a full name.
*/}}
{{- define "russ-metamentor-chart.fullname" -}}
{{- if .Values.fullnameOverride }}
{{- .Values.fullnameOverride | trunc 63 | trimSuffix "-" }}
{{- else }}
{{- $name := default .Chart.Name .Values.nameOverride }}
{{- if contains $name .Release.Name }}
{{- .Release.Name | trunc 63 | trimSuffix "-" }}
{{- else }}
{{- printf "%s-%s" .Release.Name $name | trunc 63 | trimSuffix "-" }}
{{- end }}
{{- end }}
{{- end }}

{{/*
Create chart name and version as used by the chart label.
*/}}
{{- define "russ-metamentor-chart.chart" -}}
{{- printf "%s-%s" .Chart.Name .Chart.Version | replace "+" "_" | trunc 63 | trimSuffix "-" }}
{{- end }}

{{/*
Common labels
*/}}
{{- define "russ-metamentor-chart.labels" -}}
helm.sh/chart: {{ include "russ-metamentor-chart.chart" . }}
{{ include "russ-metamentor-chart.selectorLabels" . }}
{{- if .Chart.AppVersion }}
app.kubernetes.io/version: {{ .Chart.AppVersion | quote }}
{{- end }}
app.kubernetes.io/managed-by: {{ .Release.Service }}
{{- end }}

{{/*
Selector labels
*/}}
{{- define "russ-metamentor-chart.selectorLabels" -}}
app.kubernetes.io/name: {{ include "russ-metamentor-chart.name" . }}
app.kubernetes.io/instance: {{ if .Values.instance }}{{ .Values.instance }}{{ else }}{{ .Release.Name }}{{ end }}
{{- end }}

{{/*
Create the name of the service account to use
*/}}
{{- define "russ-metamentor-chart.serviceAccountName" -}}
{{- if .Values.serviceAccount.create }}
{{- default (include "russ-metamentor-chart.fullname" .) .Values.serviceAccount.name }}
{{- else }}
{{- default "default" .Values.serviceAccount.name }}
{{- end }}
{{- end }}
