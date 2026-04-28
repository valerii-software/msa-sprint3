# Реестр событий Saga-хореографии оформления заказа

## Обзор этапов

Saga оформления заказа состоит из четырех основных этапа:

1. **Создание заказа** - Order Service формирует заказ и инициирует saga.
2. **Резервирование товаров** - Inventory Service проверяет наличие и резервирует товары.
3. **Оплата** - Payment Service списывает средства через платежный шлюз.
4. **Оформление доставки** - Delivery Service создает заявку на доставку у логистического провайдера.

## Реестр событий

| Этап                           | Тип события  | Название                 | Издатель          | Потребители                                            | Описание                                                       |
| ------------------------------ | ------------ | ------------------------ | ----------------- | ------------------------------------------------------ | -------------------------------------------------------------- |
| Создание заказа                | domain       | `OrderCreated`           | Order Service     | Inventory Service, Notification Service                | Заказ создан, требуется резервирование товаров                 |
| Успешное резервирование        | domain       | `ItemsReserved`          | Inventory Service | Payment Service, Order Service, Catalog Service        | Товары успешно зарезервированы на складе                       |
| Ошибка резервирования          | failure      | `ItemsReservationFailed` | Inventory Service | Order Service, Notification Service                    | Товары недоступны в нужном количестве                          |
| Успешная оплата                | domain       | `PaymentSucceeded`       | Payment Service   | Order Service, Notification Service                    | Платеж успешно проведен                                        |
| Ошибка оплаты                  | failure      | `PaymentFailed`          | Payment Service   | Inventory Service, Order Service, Notification Service | Платеж отклонен (недостаточно средств, ошибка шлюза и тд)      |
| Подтверждение заказа           | domain       | `OrderConfirmed`         | Order Service     | Delivery Service, Notification Service                 | Заказ оплачен и подтвержден, готов к доставке                  |
| Заявка на доставку создана     | domain       | `DeliveryRequested`      | Delivery Service  | Order Service, Notification Service                    | Заявка на доставку успешно создана у логистического провайдера |
| Ошибка создания доставки       | failure      | `DeliveryCreationFailed` | Delivery Service  | Payment Service, Order Service                         | Не удалось создать заявку на доставку                          |
| Инициирование возврата средств | compensation | `RefundInitiated`        | Payment Service   | Order Service                                          | Запущен процесс возврата средств покупателю                    |
| Успешный возврат средств       | compensation | `RefundSucceeded`        | Payment Service   | Inventory Service, Order Service, Notification Service | Средства успешно возвращены покупателю                         |
| Снятие резерва товаров         | compensation | `ItemsReleased`          | Inventory Service | Order Service, Catalog Service                         | Резвер товаров снсят, товары снова доступны для продажи        |
| Отмена заказа                  | compensation | `OrderCancelled`         | Order Service     | Notification Service                                   | Заказ отменен из-за ошибки на одном из этапов                  |
| Обновление статуса доставки    | domain       | `DeliveryStatusUpdated`  | Delivery Service  | Order Service, Notification Service                    | Изменился статус доставки (передан курьеру, доставлен и тд)    |
