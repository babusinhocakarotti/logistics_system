# Logistics System - Final UML Class Diagram (Stage 1-3)

```mermaid
classDiagram
    class Weight {
        <<ValueObject>>
        +float value
        +str unit
        +__add__(other: Weight) Weight
        +__sub__(other: Weight) Weight
        +to_kg() Weight
    }

    class OperationLog {
        <<Immutable>>
        +datetime timestamp
        +str operation_type
        +str tracking_id
        +float value
        +str resulting_state
        +to_dict() dict
        +from_dict(data) OperationLog
    }

    class BasePackage {
        <<Abstract>>
        #_tracking_id: str
        #_destination: str
        #_weight: Weight
        #_priority: int
        #_status: str
        +calculate_shipping_fee(base, per_kg)* float
        +get_handling_instructions()* str
        +update_status(new_status: str)
        +to_dict() dict
        +from_dict(data) BasePackage
    }

    class StandardPackage {
        +calculate_shipping_fee(base, per_kg) float
        +get_handling_instructions() str
    }

    class ExpressPackage {
        +calculate_shipping_fee(base, per_kg) float
        +get_handling_instructions() str
    }

    class FragilePackage {
        +calculate_shipping_fee(base, per_kg) float
        +get_handling_instructions() str
    }

    class Hub {
        -_hub_id: str
        -_name: str
        -_coordinates: tuple
        +add_package(package: BasePackage)
        +to_dict() dict
    }

    class Courier {
        -_courier_id: str
        -_name: str
        -_max_weight_capacity: Weight
        -_current_load: Weight
        +assign_package(package: BasePackage) bool
        +clear_deliveries() List~BasePackage~
        +to_dict() dict
    }

    class Route {
        -_source_hub: Hub
        -_destination_hub: Hub
        -_distance: float
        +calculate_haversine_distance(h1, h2) float
    }

    class DeliverySystem {
        -_packages: Dict
        -_hubs: Dict
        -_couriers: Dict
        -_routes: List
        -_operation_logs: List
        +register_package(package: BasePackage) bool
        +filter_packages(...) List
        +compute_total_weight_from_logs() Weight
        +generate_monthly_summary() dict
        +calculate_estimated_cost(package: BasePackage) float
        +get_shortest_route(start, end) tuple
        +detect_anomalies() List
        +get_analytics() dict
        +save_to_file(filepath)
        +load_from_file(filepath)
    }

    BasePackage <|-- StandardPackage
    BasePackage <|-- ExpressPackage
    BasePackage <|-- FragilePackage
    BasePackage *-- Weight
    Courier *-- Weight
    DeliverySystem "1" o-- "*" BasePackage
    DeliverySystem "1" o-- "*" Hub
    DeliverySystem "1" o-- "*" Courier
    DeliverySystem "1" o-- "*" Route
    DeliverySystem "1" *-- "*" OperationLog
    Hub "1" -- "*" Route
```