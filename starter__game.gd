extends Node3D
## The tiny game loop: collect every star.

var total := 0
var got := 0
@onready var score: Label = $UI/Score


func _ready() -> void:
	for s in get_tree().get_nodes_in_group("stars"):
		total += 1
		s.collected.connect(_on_star)
	_update()


func _on_star() -> void:
	got += 1
	_update()


func _update() -> void:
	score.text = "Stars: %d / %d" % [got, total] if got < total else "You got every star!"
