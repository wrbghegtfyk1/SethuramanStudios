extends Area3D
## A spinning star. Touch it to collect it.

signal collected

func _ready() -> void:
	add_to_group("stars")
	body_entered.connect(_on_body_entered)


func _process(delta: float) -> void:
	rotate_y(2.0 * delta)
	$Mesh.position.y = sin(Time.get_ticks_msec() / 300.0) * 0.15


func _on_body_entered(body: Node) -> void:
	if body is CharacterBody3D:
		collected.emit()
		queue_free()
