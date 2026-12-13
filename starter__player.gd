extends CharacterBody3D
## Third-person hero for phones and PCs: on-screen joystick + jump button on a touch screen,
## WASD / arrows + Space on a keyboard. Drag the right half of the screen (or the mouse) to turn the camera.

@export var speed := 6.0
@export var jump_speed := 7.5
@export var turn_speed := 0.006

var gravity: float = ProjectSettings.get_setting("physics/3d/default_gravity")
@onready var pivot: Node3D = $CameraPivot
@onready var body: Node3D = $Body
var touch   # the on-screen controls (if there are any)


func _ready() -> void:
	touch = get_tree().get_first_node_in_group("touch_controls")


func _unhandled_input(event: InputEvent) -> void:
	# mouse look on PC while the right button is held
	if event is InputEventMouseMotion and Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT):
		pivot.rotation.y -= event.relative.x * turn_speed
		pivot.rotation.x = clampf(pivot.rotation.x - event.relative.y * turn_speed, -0.6, 0.4)


func _physics_process(delta: float) -> void:
	var input := Vector2.ZERO
	if touch:
		input = touch.move
		pivot.rotation.y -= touch.look.x * turn_speed
		pivot.rotation.x = clampf(pivot.rotation.x - touch.look.y * turn_speed, -0.6, 0.4)
		touch.look = Vector2.ZERO
	var keys := Vector2(
		float(Input.is_physical_key_pressed(KEY_D) or Input.is_physical_key_pressed(KEY_RIGHT)) - float(Input.is_physical_key_pressed(KEY_A) or Input.is_physical_key_pressed(KEY_LEFT)),
		float(Input.is_physical_key_pressed(KEY_S) or Input.is_physical_key_pressed(KEY_DOWN)) - float(Input.is_physical_key_pressed(KEY_W) or Input.is_physical_key_pressed(KEY_UP)))
	if keys != Vector2.ZERO:
		input = keys.normalized()
	var want_jump: bool = Input.is_physical_key_pressed(KEY_SPACE) or (touch != null and touch.jump)
	if not is_on_floor():
		velocity.y -= gravity * delta
	elif want_jump:
		velocity.y = jump_speed
	# move relative to where the camera is looking
	var dir := (pivot.global_basis * Vector3(input.x, 0, input.y))
	dir.y = 0
	dir = dir.normalized() * input.length()
	velocity.x = dir.x * speed
	velocity.z = dir.z * speed
	if dir.length() > 0.1:
		body.rotation.y = lerp_angle(body.rotation.y, atan2(dir.x, dir.z), 10.0 * delta)
	move_and_slide()
	if global_position.y < -20.0:
		global_position = Vector3(0, 2, 4)
		velocity = Vector3.ZERO
