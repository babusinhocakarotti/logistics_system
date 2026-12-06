# Logistics System - Stage 1 UML Class Diagram

```mermaid
classDiagram
    class Package {
        +str tracking_id
        +str destination
        +float weight
        +int priority
        +str sender
        +str recipient
        +str status
        +datetime created_at
        +Optional~datetime~ delivered_at
        +Optional~str~ assigned_courier_id
        +update_status(new_status: str)
    }

    class Hub {
        +str hub_id
        +str name
        +tuple~float, float~ coordinates
        +List~Package~ inventory
        +List~Route~ connected_routes
        +add_package(package: Package)
        +remove_package(package: Package)
    }

    class Courier {
        +str courier_id
        +str name
        +float max_weight_capacity
        +float current_load
        +List~Package~ assigned_packages
        +bool is_available
        +assign_package(package: Package) bool
        +clear_deliveries()
    }

    class Route {
        +Hub source_hub
        +Hub destination_hub
        +float distance
    }

    class DeliverySystem {
        +Dict~str, Package~ packages
        +Dict~str, Hub~ hubs
        +Dict~str, Courier~ couriers
        +List~Route~ routes
        +register_package(package: Package) bool
        +find_package(tracking_id: str) Optional~Package~
        +register_hub(hub: Hub)
        +register_courier(courier: Courier)
        +add_route(route: Route)
        +sort_packages(by: str) List~Package~
    }

    DeliverySystem "1" o-- "*" Package : manages
    DeliverySystem "1" o-- "*" Hub : manages
    DeliverySystem "1" o-- "*" Courier : manages
    DeliverySystem "1" o-- "*" Route : manages
    Hub "1" o-- "*" Package : stores
    Hub "1" -- "*" Route : connects
    Courier "1" o-- "*" Package : delivers
```