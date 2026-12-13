extends Control
## On-screen controls: a joystick on the left half of the screen, a jump button bottom-right,
## and dragging anywhere else on the right turns the camera. Hidden on PCs until the screen is touched.

var move := Vector2.ZERO      # -1..1, read by the player
var look := Vector2.ZERO      # pixels dragged since last frame
var jump := false

var stick_finger := -1
var stick_centre := Vector2.ZERO
var stick_pos := Vector2.ZERO
var look_finger := -1
var jump_finger := -1
var shown := false
const RADIUS := 90.0


func _ready() -> void:
	add_to_group("touch_controls")
	shown = DisplayServer.is_touchscreen_available() and OS.has_feature("mobile")


func _jump_rect() -> Rect2:
	return Rect2(size - Vector2(220, 220), Vector2(170, 170))


func _input(event: InputEvent) -> void:
	if event is InputEventScreenTouch:
		shown = true
		if event.pressed:
			if _jump_rect().has_point(event.position):
				jump_finger = event.index
				jump = true
			elif event.position.x < size.x * 0.5 and stick_finger == -1:
				stick_finger = event.index
				stick_centre = event.position
				stick_pos = event.position
			elif look_finger == -1:
				look_finger = event.index
		else:
			if event.index == stick_finger:
				stick_finger = -1
				move = Vector2.ZERO
			elif event.index == look_finger:
				look_finger = -1
			elif event.index == jump_finger:
				jump_finger = -1
				jump = false
		queue_redraw()
	elif event is InputEventScreenDrag:
		if event.index == stick_finger:
			stick_pos = event.position
			var d: Vector2 = stick_pos - stick_centre
			if d.length() > RADIUS:
				d = d.normalized() * RADIUS
			move = d / RADIUS
			queue_redraw()
		elif event.index == look_finger:
			look += event.relative


func _draw() -> void:
	if not shown:
		return
	var base := stick_centre if stick_finger != -1 else Vector2(180, size.y - 180)
	draw_circle(base, RADIUS, Color(1, 1, 1, 0.12))
	draw_arc(base, RADIUS, 0, TAU, 48, Color(1, 1, 1, 0.35), 3.0)
	draw_circle(base + move * RADIUS, 38, Color(1, 1, 1, 0.45))
	var j := _jump_rect()
	draw_circle(j.get_center(), 70, Color(0.27, 0.59, 1.0, 0.55 if jump else 0.3))
	draw_string(get_theme_default_font(), j.get_center() + Vector2(-34, 10), "JUMP", HORIZONTAL_ALIGNMENT_LEFT, -1, 26, Color.WHITE)
