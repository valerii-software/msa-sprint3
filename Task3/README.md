# Task 3. Динамическое масштабирование в Kubernetes

## Часть 1. Масштабирование по памяти

### 1. Запуск Minikube и активация metrics-server

```bash
minikube start
minikube addons enable metrics-server
```

### \* Сборка кастомного образа для arm

```bash
git clone https://github.com/Yandex-Practicum/scaletestapp.git /tmp/scaletestapp
cd /tmp/scaletestapp
git fetch origin pull/1/head:arm64-fix
git checkout arm64-fix
docker build -t scaletestapp:local .
сd -
minikube image load scaletestapp:local
```

### 2. Применение манифестов

```bash
kubectl apply -f deployment.yaml
kubectl apply -f service.yaml
kubectl apply -f hpa-memory.yaml
```

### 3. Проверка состояния

```bash
kubectl get pods
kubectl get hpa
kubectl top pods
```

### 4. Получение URL приложения

```bash
minikube service scaletestapp --url
```

### 5. Нагрузочное тестирование

Перейти в директории Task3 и запустить Locust:

```bash
cd Task3
locust
```

Открыть http://localhost:8089, указать URL приложения из шага 4, задать количество пользователей и запустить тест.

### 6. Мониторинг масштабирования

```bash
# В отдельном терминале - наблюдать за HPA
kubectl get hpa -w

# Или открыть дашборд
minikube dashboard
```

---

## Часть 2. Масштабирование по RPS (Prometheus)

### 1. Установка Prometheus

```bash
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo update

helm install prometheus prometheus-community/kube-prometheus-stack -f prometheus-values.yaml
```

### 2. Проверка метрик в Prometheus UI

```bash
kubectl port-forward svc/prometheus-kube-prometheus-prometheus 9090:9090
```

Открыть http://localhost:9090, перейти в Graph, ввести запрос:

```
http_requests_total
```

Убедиться, что метрики от scaletestapp отображаются:

![Prometheus UI - метрики приложения](./resources/prometheus.png)
![Результаты нагрузочного тестирования Locust](./resources/locust.png)
![Масштабирование сервисов в Kubernetes](./resources/services.png)

### 3. Установка Prometheus Adapter

```bash
helm install prometheus-adapter prometheus-community/prometheus-adapter -f prometheus-adapter-values.yaml
```

### 4. Проверка кастомных метрик

```bash
kubectl get --raw "/apis/custom.metrics.k8s.io/v1beta1/namespaces/default/pods/*/http_requests_per_second" | jq .
```

### 5. Удаление HPA по памяти и применение HPA по RPS

```bash
kubectl delete hpa scaletestapp-hpa-memory
kubectl apply -f hpa-rps.yaml
```

### 6. Нагрузочное тестирование и мониторинг

```bash
locust
kubectl get hpa -w
```

Скриншоты, увеличение реплик в ответ на нагрузку:
![Старт нагрузки, масштабирование с 3 до 6](./resources/rps_3_to_6.png)
![Продолжение нагрузки, масштабирование с 6 до 10](./resources/rps_6_to_10.png)
![Продолжение нагрузки с 10 репликами](./resources/rps_10.png)
![Работа максимального кол-ва реплик под нагрузкой](./resources/peak_load_success.png)
---

## Файлы в директории

| Файл                             | Описание                                                       |
| -------------------------------- | -------------------------------------------------------------- |
| `resources`                      | Папка со скриншотами тестирования                              |
| `deployment.yaml`                | Deployment тестового приложения (1 реплика, 30Mi memory limit) |
| `service.yaml`                   | Service (NodePort) для доступа к приложению                    |
| `hpa-memory.yaml`                | HPA по утилизации памяти (80%, max 10 реплик)                  |
| `hpa-rps.yaml`                   | HPA по RPS (custom metric из Prometheus)                       |
| `locustfile.py`                  | Сценарий нагрузочного тестирования для Locust                  |
| `prometheus-values.yaml`         | Helm values для kube-prometheus-stack                          |
| `prometheus-adapter-values.yaml` | Helm values для prometheus-adapter                             |
