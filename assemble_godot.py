import os, shutil

root = "project"
for d in [
    "assets/models", "assets/textures", "assets/audio", "assets/video",
    "assets/icons", "assets/fonts", "data", "scenes", "shaders", "build",
    "scripts/autoload", "scripts/player", "scripts/world/appliances",
    "scripts/npc", "scripts/ui", "scripts/core", "tests"
]:
    os.makedirs(os.path.join(root, d), exist_ok=True)

src_orig = "larek_src/larek-original"
for s, d in [
    ("models", "assets/models"), ("tex", "assets/textures"),
    ("audio", "assets/audio"), ("video", "assets/video"),
    ("icons", "assets/icons"), ("fonts", "assets/fonts")
]:
    sp = os.path.join(src_orig, s)
    dp = os.path.join(root, d)
    if os.path.isdir(sp):
        shutil.copytree(sp, dp, dirs_exist_ok=True)

def w(rel, content):
    with open(os.path.join(root, rel), "w", encoding="utf-8") as f:
        f.write(content.lstrip("\n"))

w("project.godot", '''
config_version=5

[application]
config/name="Ларёк 1992"
config/version="248"
run/main_scene="res://scenes/main.tscn"
config/features=PackedStringArray("4.3", "Mobile")
config/icon="res://assets/icons/box.png"

[audio]
buses/default_bus_layout="res://default_bus_layout.tres"

[autoload]
AssetRegistry="*res://scripts/autoload/asset_registry.gd"
AudioManager="*res://scripts/autoload/audio_manager.gd"
GameState="*res://scripts/autoload/game_state.gd"

[display]
window/size/viewport_width=1280
window/size/viewport_height=720
window/stretch/mode="canvas_items"
window/stretch/aspect="expand"
window/handheld/orientation=0

[input_devices]
pointing/emulate_touch_from_mouse=true

[rendering]
renderer/rendering_method="mobile"
renderer/rendering_method.mobile="mobile"
textures/vram_compression/import_etc2_astc=true
''')

w("default_bus_layout.tres", '''
[gd_resource type="AudioBusLayout" load_steps=3 format=3]

[sub_resource type="AudioEffectLimiter" id="Lim1"]
ceiling_db = -6.0
threshold_db = -6.0

[sub_resource type="AudioEffectBandPassFilter" id="TvEQ"]
cutoff_hz = 1650.0

[resource]
bus/0/effect/0/effect = SubResource("Lim1")
bus/0/effect/0/enabled = true
bus/1/name = &"SFX"
bus/1/send = &"Master"
bus/2/name = &"UI"
bus/2/send = &"Master"
bus/3/name = &"Ambience"
bus/3/send = &"Master"
bus/4/name = &"Weather"
bus/4/send = &"Master"
bus/5/name = &"TV"
bus/5/send = &"Master"
bus/5/effect/0/effect = SubResource("TvEQ")
bus/5/effect/0/enabled = true
bus/6/name = &"Radio"
bus/6/send = &"Master"
bus/7/name = &"Music"
bus/7/send = &"Master"
bus/8/name = &"Voices"
bus/8/send = &"Master"
''')

w("export_presets.cfg", '''
[preset.0]
name="Android"
platform="Android"
runnable=true
dedicated_server=false
custom_features=""
export_filter="all_resources"
include_filter="data/*.json,assets/video/*.bin,assets/video/*.mp4"
exclude_filter=""
export_path="build/larek-1992-build248-godot4.apk"

[preset.0.options]
custom_template/use_gradle_build=false
architectures/armeabi-v7a=false
architectures/arm64-v8a=true
version/code=248
version/name="248.0"
package/unique_name="com.larek.game"
package/name="Ларёк 1992"
package/signed=true
keystore/debug="/root/.android/debug.keystore"
keystore/debug_user="androiddebugkey"
keystore/debug_password="android"
screen/immersive_mode=true
''')

w("scenes/main.tscn", '''
[gd_scene load_steps=2 format=3]
[ext_resource type="Script" path="res://scripts/main.gd" id="1_m"]
[node name="Main" type="Node3D"]
script = ExtResource("1_m")
''')

w("scripts/autoload/asset_registry.gd", '''
extends Node
const MODELS_DIR := "res://assets/models/"
const TEXTURES_DIR := "res://assets/textures/"
const AUDIO_DIR := "res://assets/audio/"
const ICONS_DIR := "res://assets/icons/"
var _sc: Dictionary = {}
var _tx: Dictionary = {}
var _au: Dictionary = {}

func instantiate_model(fn: String, parent: Node = null) -> Node3D:
\tvar p := MODELS_DIR + (fn if fn.ends_with(".glb") else fn + ".glb")
\tif not _sc.has(p):
\t\tif ResourceLoader.exists(p):
\t\t\t_sc[p] = load(p)
\tvar ps = _sc.get(p, null)
\tif ps is PackedScene:
\t\tvar inst := ps.instantiate() as Node3D
\t\tif inst != null:
\t\t\tif inst is MeshInstance3D and inst.mesh == null:
\t\t\t\tinst.free()
\t\t\t\treturn null
\t\t\t_strip_empty_meshes(inst)
\t\t\tif parent != null:
\t\t\t\tparent.add_child(inst)
\t\treturn inst
\treturn null

func _strip_empty_meshes(root: Node) -> void:
\tfor child in root.get_children():
\t\tif child is MeshInstance3D and child.mesh == null:
\t\t\troot.remove_child(child)
\t\t\tchild.free()
\t\telse:
\t\t\t_strip_empty_meshes(child)

func load_audio(fn: String) -> AudioStream:
\tvar p := AUDIO_DIR + (fn if fn.ends_with(".mp3") else fn + ".mp3")
\tif not _au.has(p) and ResourceLoader.exists(p):
\t\t_au[p] = load(p)
\treturn _au.get(p, null) as AudioStream

func load_icon(fn: String) -> Texture2D:
\tvar p := ICONS_DIR + (fn if fn.ends_with(".png") else fn + ".png")
\tif not _tx.has(p) and ResourceLoader.exists(p):
\t\t_tx[p] = load(p)
\treturn _tx.get(p, null) as Texture2D

func make_mat(color: Color, roughness: float = 0.85, metallic: float = 0.0) -> StandardMaterial3D:
\tvar m := StandardMaterial3D.new()
\tm.albedo_color = color
\tm.roughness = roughness
\tm.metallic = metallic
\tm.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
\treturn m
''')

w("scripts/autoload/game_state.gd", '''
extends Node
signal toast_requested(msg: String, dur: float)
signal state_changed()
const BUILD := 248
const SAVE_PATH := "user://larek1992.sav"
const ADMIN_CODE := "larek1992"
const INTERCOM_CODE := "1992"
const InventoryModel = preload("res://scripts/core/inventory.gd")
const EconomyModel = preload("res://scripts/core/kiosk_economy.gd")
const DoorRulesModel = preload("res://scripts/core/door_rules.gd")
const DayCycleModel = preload("res://scripts/core/day_cycle.gd")
const FridgeModel = preload("res://scripts/core/fridge_system.gd")
const RopeModel = preload("res://scripts/core/rope_system.gd")

var admin_enabled: bool = false
var is_playing_guitar: bool = false
var guitar_hint_timer: float = 0.0
var inventory = InventoryModel.new()
var economy = EconomyModel.new()
var doors = DoorRulesModel.new()
var clock = DayCycleModel.new()
var fridge = FridgeModel.new()
var rope = RopeModel.new(10.92)
var state: Dictionary = {
	"build": 248, "year": 1992, "month": 11, "day": 14, "hour": 8.25,
	"money": 5000, "hunger": 82.0, "thirst": 80.0, "energy": 88.0,
	"seller": false, "apt_door_locked": true, "has_apt_key": true,
	"held_item": "", "tv_on": false, "tv_channel": 1, "radio_on": false,
	"kiosk_stock": {}, "prices": {}
}

func _ready() -> void:
	rope.max_height = 10.26
	economy.new_game()
	inventory.add("key_apartment", 1)
	inventory.add("key_entrance", 1)
	inventory.add("guitar", 1)
	clock.day_changed.connect(_on_day_changed)
	_sync_economy_state()
	clock.year = int(state["year"])
	clock.month = int(state["month"])
	clock.day = int(state["day"])
	clock.hour = 8
	clock.minute = 15

func _process(delta: float) -> void:
	if guitar_hint_timer > 0.0:
		guitar_hint_timer = maxf(0.0, guitar_hint_timer - delta)
	clock.update(delta)
	fridge.update(delta)
	doors.tick(delta)
	state["year"] = clock.year
	state["month"] = clock.month
	state["day"] = clock.day
	state["hour"] = float(clock.hour) + float(clock.minute) / 60.0
	state["money"] = economy.money
	state["apt_door_locked"] = doors.apartment_door_locked

func _on_day_changed(day_index: int) -> void:
	while economy.day < day_index:
		economy.advance_day()
	state["economy_day"] = economy.day
	_sync_economy_state()
	state_changed.emit()

func _sync_economy_state() -> void:
	var stock_copy: Dictionary = {}
	for id in economy.stock:
		stock_copy[id] = economy.quantity(id)
	state["kiosk_stock"] = stock_copy
	state["prices"] = economy.prices.duplicate(true)

func notify(msg: String, dur: float = 3.0) -> void:
	toast_requested.emit(msg, dur)

func add_money(v: int) -> void:
	if economy.earn(v):
		state["money"] = economy.money
		_sync_economy_state()
		state_changed.emit()

func format_clock() -> String:
	return clock.format_clock()

func save_game() -> void:
	state["seller"] = false
	state["held_item"] = inventory.hand
	state["is_playing_guitar"] = is_playing_guitar
	_sync_economy_state()
	var payload := {
		"version": 2,
		"state": state.duplicate(true),
		"inventory": inventory.capture(),
		"economy": economy.capture(),
		"doors": doors.capture(),
		"clock": clock.capture(),
		"fridge": fridge.capture(),
		"rope": rope.capture()
	}
	var f := FileAccess.open(SAVE_PATH, FileAccess.WRITE)
	if f == null:
		notify("Ошибка сохранения", 2.0)
		return
	f.store_string(JSON.stringify(payload))
	f.close()
	notify("Сохранено (Build 248 · Godot 4.3)", 2.0)

func load_game() -> bool:
	if not FileAccess.file_exists(SAVE_PATH):
		notify("Сохранение не найдено", 2.0)
		return false
	var f := FileAccess.open(SAVE_PATH, FileAccess.READ)
	if f == null:
		notify("Ошибка чтения сохранения", 2.0)
		return false
	var parsed: Variant = JSON.parse_string(f.get_as_text())
	f.close()
	if not parsed is Dictionary or int(parsed.get("version", 0)) != 2:
		notify("Файл сохранения повреждён или несовместим", 2.0)
		return false
	var next_inventory = InventoryModel.new()
	var next_economy = EconomyModel.new()
	var next_doors = DoorRulesModel.new()
	var next_clock = DayCycleModel.new()
	var next_fridge = FridgeModel.new()
	var next_rope = RopeModel.new(10.92)
	next_rope.max_height = 10.26
	if not next_inventory.restore(parsed.get("inventory", {})):
		notify("Ошибка данных инвентаря", 2.0)
		return false
	if not next_economy.restore(parsed.get("economy", {})):
		notify("Ошибка данных торговли", 2.0)
		return false
	if not next_doors.restore(parsed.get("doors", {})):
		notify("Ошибка данных дверей", 2.0)
		return false
	if not next_clock.restore(parsed.get("clock", {})):
		notify("Ошибка даты и времени", 2.0)
		return false
	if parsed.has("fridge") and not next_fridge.restore(parsed.get("fridge", {})):
		notify("Ошибка данных холодильника", 2.0)
		return false
	if parsed.has("rope") and not next_rope.restore(parsed.get("rope", {})):
		notify("Ошибка данных лестницы", 2.0)
		return false
	if not parsed.state is Dictionary:
		notify("Ошибка состояния игры", 2.0)
		return false
	inventory = next_inventory
	economy = next_economy
	doors = next_doors
	clock = next_clock
	fridge = next_fridge
	rope = next_rope
	state = parsed.state.duplicate(true)
	is_playing_guitar = inventory.hand == "guitar"
	guitar_hint_timer = 0.0
	_sync_economy_state()
	state_changed.emit()
	notify("Загрузка завершена", 2.0)
	return true
''')

w("scripts/autoload/audio_manager.gd", '''
extends Node
const MAX_VOICES := 24
var _pool3d: Array[AudioStreamPlayer3D] = []
var _amb: AudioStreamPlayer
var _tv: AudioStreamPlayer3D
var _radio: AudioStreamPlayer3D

func _ready() -> void:
\tfor i in range(MAX_VOICES):
\t\tvar p := AudioStreamPlayer3D.new()
\t\tp.bus = &"SFX"
\t\tadd_child(p)
\t\t_pool3d.append(p)
\t_amb = AudioStreamPlayer.new()
\t_amb.bus = &"Ambience"
\t_amb.stream = AssetRegistry.load_audio("city.mp3")
\t_amb.volume_db = -9.0
\tadd_child(_amb)
\t_tv = AudioStreamPlayer3D.new()
\t_tv.bus = &"TV"
\tadd_child(_tv)
\t_radio = AudioStreamPlayer3D.new()
\t_radio.bus = &"Radio"
\t_radio.stream = AssetRegistry.load_audio("radio.mp3")
\tadd_child(_radio)

func start_ambience() -> void:
\tif _amb.stream != null and not _amb.playing:
\t\t_amb.play()

func play_3d(clip: String, pos: Vector3, vol_db: float = 0.0) -> void:
\tvar s := AssetRegistry.load_audio(clip)
\tif s == null:
\t\treturn
\tfor p in _pool3d:
\t\tif not p.playing:
\t\t\tp.global_position = pos
\t\t\tp.stream = s
\t\t\tp.volume_db = vol_db
\t\t\tp.play()
\t\t\treturn

func set_tv(pos: Vector3, on: bool, ch: int) -> void:
\t_tv.global_position = pos
\tif not on:
\t\t_tv.stop()
\t\treturn
\tvar c := ((ch - 1) % 10) + 1
\t_tv.stream = AssetRegistry.load_audio("tv_ch%d.mp3" % c)
\tif _tv.stream != null:
\t\t_tv.play()

func set_radio(pos: Vector3, on: bool) -> void:
\t_radio.global_position = pos
\tif on and _radio.stream != null:
\t\t_radio.play()
\telse:
\t\t_radio.stop()
''')

w("scripts/player/player_controller.gd", '''
extends CharacterBody3D
class_name PlayerController
signal prompt_changed(txt: String)
var head: Node3D
var camera: Camera3D
var ray: RayCast3D
var flashlight: SpotLight3D
var yaw: float = 0.0
var pitch: float = 0.0
var touch_move: Vector2 = Vector2.ZERO
var _target: Node = null
var _step_acc: float = 0.0
var _body_col: CollisionShape3D
var _capsule: CapsuleShape3D
var crouched: bool = false
var sprint_enabled: bool = false

func _ready() -> void:
\t_body_col = CollisionShape3D.new()
\t_capsule = CapsuleShape3D.new()
\t_capsule.radius = 0.28
\t_capsule.height = 1.72
\t_body_col.shape = _capsule
\t_body_col.position = Vector3(0, 0.86, 0)
\tadd_child(_body_col)
\thead = Node3D.new()
\thead.position = Vector3(0, 1.62, 0)
\tadd_child(head)
\tcamera = Camera3D.new()
\tcamera.fov = 72.0
\tcamera.near = 0.05
\tcamera.far = 420.0
\tcamera.current = true
\thead.add_child(camera)
\tray = RayCast3D.new()
\tray.target_position = Vector3(0, -0.85, -3.8)
\tray.collision_mask = 3
\tcamera.add_child(ray)
\tflashlight = SpotLight3D.new()
\tflashlight.visible = false
\tflashlight.spot_range = 18.0
\tcamera.add_child(flashlight)
\tglobal_position = Vector3(45.4, 2.7, 79.0)

func apply_look(d: Vector2) -> void:
\tyaw -= d.x
\tpitch = clampf(pitch - d.y, -1.4, 1.4)
\trotation.y = yaw
\thead.rotation.x = pitch

func _physics_process(delta: float) -> void:
\tif GameState.rope.is_attached:
\t\tvar ladder_move: float = touch_move.y
\t\tif Input.is_key_pressed(KEY_W) or Input.is_key_pressed(KEY_UP):
\t\t\tladder_move = -1.0
\t\telif Input.is_key_pressed(KEY_S) or Input.is_key_pressed(KEY_DOWN):
\t\t\tladder_move = 1.0
\t\tGameState.rope.set_original_ladder_input(ladder_move)
\t\tGameState.rope.tick(delta)
\t\tglobal_position = Vector3(40.7, 2.6 + GameState.rope.height, 74.8)
\t\tvelocity = Vector3.ZERO
\t\tmove_and_slide()
\telse:
\t\tif not is_on_floor():
\t\t\tvelocity.y -= 14.5 * delta
\t\tif Input.is_key_pressed(KEY_SPACE) and is_on_floor():
\t\t\tvelocity.y = 4.6
\t\tvar mv := touch_move
\t\tif Input.is_key_pressed(KEY_W): mv.y -= 1.0
\t\tif Input.is_key_pressed(KEY_S): mv.y += 1.0
\t\tif Input.is_key_pressed(KEY_A): mv.x -= 1.0
\t\tif Input.is_key_pressed(KEY_D): mv.x += 1.0
\t\tvar dir := (transform.basis * Vector3(mv.x, 0, mv.y)).normalized()
\t\tvar speed := 3.8
\t\tif sprint_enabled or Input.is_key_pressed(KEY_SHIFT):
\t\t\tspeed = 6.0
\t\tif crouched:
\t\t\tspeed = 2.1
\t\tvelocity.x = dir.x * speed
\t\tvelocity.z = dir.z * speed
\t\tmove_and_slide()
\tif is_on_floor() and Vector2(velocity.x, velocity.z).length() > 0.5:
\t\t_step_acc += Vector2(velocity.x, velocity.z).length() * delta
\t\tif _step_acc > 1.7:
\t\t\t_step_acc = 0.0
\t\t\tAudioManager.play_3d("walk_snow.mp3", global_position, -6.0)
\t_target = null
\tif ray.is_colliding():
\t\tvar c := ray.get_collider() as Node
\t\tif c != null:
\t\t\tvar collision_point := ray.get_collision_point()
\t\t\tif c.has_method("get_interaction_range"):
\t\t\t\tvar interaction_distance := camera.global_position.distance_to(collision_point)
\t\t\t\tif interaction_distance > float(c.get_interaction_range()):
\t\t\t\t\tprompt_changed.emit("")
\t\t\t\t\treturn
\t\t\tif c.has_method("is_handle_hit") and not bool(c.is_handle_hit(collision_point)):
\t\t\t\tprompt_changed.emit("")
\t\t\t\treturn
\t\t\tif c.has_method("get_prompt"):
\t\t\t\t_target = c
\t\t\t\tprompt_changed.emit(str(c.get_prompt()))
\t\t\t\treturn
\tprompt_changed.emit("")

func toggle_sprint() -> void:
\tsprint_enabled = not sprint_enabled

func toggle_crouch() -> void:
\tcrouched = not crouched
\t_capsule.height = 1.15 if crouched else 1.72
\t_body_col.position.y = _capsule.height * 0.5
\thead.position.y = 1.08 if crouched else 1.62

func jump() -> void:
\tif is_on_floor():
\t\tvelocity.y = 4.6

func _input(event: InputEvent) -> void:
\tif event is InputEventKey and event.pressed and not event.echo and event.keycode == KEY_C:
\t\ttoggle_crouch()
\telif event is InputEventKey and event.pressed and not event.echo and event.keycode == KEY_F:
\t\tflashlight.visible = not flashlight.visible

func interact() -> void:
\tif _target != null and _target.has_method("on_interact"):
\t\t_target.on_interact(self)
''')

w("scripts/npc/npc_actor.gd", '''
extends CharacterBody3D
class_name NpcActor
signal spoken(npc_name: String, dialogue_id: String, line: String)
var npc_id: String = ""
var display_name: String = "Прохожий"
var dialogue_id: String = ""
var model_file: String = ""
var waypoints: Array[Vector3] = []
var waypoint_index: int = 0
var move_speed: float = 1.25
var talk_remaining: float = 0.0
var ragdolled: bool = false
var hit_force: float = 0.0
func configure(id: String, title: String, dialog: String, model: String, route: Array[Vector3] = []) -> void:
	npc_id = id
	display_name = title
	dialogue_id = dialog
	model_file = model
	waypoints = route.duplicate()
func _ready() -> void:
	var shape_node := CollisionShape3D.new()
	var capsule := CapsuleShape3D.new()
	capsule.radius = 0.27
	capsule.height = 1.72
	shape_node.shape = capsule
	shape_node.position.y = 0.86
	add_child(shape_node)
	if not model_file.is_empty():
		var registry: Node = get_node_or_null("/root/AssetRegistry")
		if registry != null:
			var visual: Variant = registry.call("instantiate_model", model_file, self)
			if visual is Node3D:
				visual.position = Vector3.ZERO
func get_prompt() -> String:
	return "" if ragdolled else "Поговорить: " + display_name
func on_interact(_player: Node) -> void:
	if ragdolled:
		return
	talk_remaining = 4.0
	spoken.emit(display_name, dialogue_id, _dialogue_line())
func _dialogue_line() -> String:
	match npc_id.to_lower():
		"marat":
			return "Ты с ларька дяди Толи? Смотри, что есть. Деньги вперёд, вопросов не задавать. В девять меня тут уже нет."
		"mihalych":
			return "Здорово. Давно в наших краях? Смотри под ноги — зимой скользко."
		"nyura":
			return "Ох, молодёжь... На улице мороз, а вы всё ходите."
		"olya":
			return "Здравствуй. Что хотел?"
		"serega":
			return "Привет, сосед. Как дела?"
		_:
			return "Здорово, коммерсант. Чего хотел?"
func apply_hit(force: Vector3) -> bool:
	hit_force = force.length()
	if hit_force < 8.0 or ragdolled:
		return false
	ragdolled = true
	talk_remaining = 0.0
	velocity = force
	return true
func revive() -> void:
	ragdolled = false
	velocity = Vector3.ZERO
	waypoint_index = 0
func _physics_process(delta: float) -> void:
	if ragdolled:
		velocity.y -= 14.5 * delta
		move_and_slide()
		return
	if talk_remaining > 0.0:
		talk_remaining = maxf(0.0, talk_remaining - delta)
		velocity.x = move_toward(velocity.x, 0.0, 8.0 * delta)
		velocity.z = move_toward(velocity.z, 0.0, 8.0 * delta)
		move_and_slide()
		return
	if waypoints.size() < 2:
		return
	var target := waypoints[waypoint_index]
	var offset := Vector3(target.x - global_position.x, 0.0, target.z - global_position.z)
	if offset.length() < 0.35:
		waypoint_index = (waypoint_index + 1) % waypoints.size()
		return
	var direction := offset.normalized()
	velocity.x = direction.x * move_speed
	velocity.z = direction.z * move_speed
	velocity.y = -0.5
	look_at(global_position + direction, Vector3.UP)
	move_and_slide()
''')

w("scripts/world/kiosk_actor.gd", '''
extends StaticBody3D
signal requested
func get_prompt() -> String:
    return "Торговать в ларьке"
func on_interact(_player: Node) -> void:
    requested.emit()
''')

w("scripts/world/fridge_actor.gd", '''
extends StaticBody3D
signal requested
func get_prompt() -> String:
    return "Открыть / закрыть холодильник ЗИЛ"
func on_interact(_player: Node) -> void:
    requested.emit()
''')

w("scripts/world/door_actor.gd", '''
extends StaticBody3D
signal requested
var prompt_text: String = "Открыть"
var require_handle: bool = false
var handle_pivot: Node3D
var handle_local_position: Vector3 = Vector3.ZERO
var interaction_range: float = 1.0
var blocks_player: bool = true

func _ready() -> void:
    if not blocks_player:
        collision_layer = 2
        collision_mask = 0

func get_prompt() -> String:
    return prompt_text

func get_interaction_range() -> float:
    return interaction_range

func is_handle_hit(world_point: Vector3) -> bool:
    if not require_handle:
        return true
    if handle_pivot == null:
        return false
    return world_point.distance_to(handle_pivot.to_global(handle_local_position)) <= 0.22

func on_interact(_player: Node) -> void:
    requested.emit()
''')

w("scripts/main.gd", '''
extends Node3D
const GoodsCatalog = preload("res://scripts/core/goods.gd")
var player: PlayerController
var _bus: Node3D
var _bus_path: Path3D
var _bus_follow: PathFollow3D
var _bus_speed: float = 8.0
var _bus_wait: float = 0.0
var _bus_stop_offsets: Array[float] = []
var _bus_stop_pocket_offsets: Array[float] = []
var _bus_current_pocket_offset: float = 0.0
var _bus_next_stop: int = 0
var _npc_actors: Array[NpcActor] = []
var _dialog_box: PanelContainer
var _dialog_name: Label
var _dialog_text: Label
var _fridge_door_pivot: Node3D
var _fridge_freezer_pivot: Node3D
var _fridge_light: OmniLight3D
var _kiosk_lamp: OmniLight3D
var _apartment_door_actor: Variant
var _entrance_door_actor: Variant
var _apartment_door_pivot: Node3D
var _entrance_door_pivot: Node3D
var _ladder_base_actor: Variant
var _ladder_top_actor: Variant
var _roof_hatch_actor: Variant
var _roof_exit_actor: Variant
var _roof_hatch_pivot: Node3D
var _roof_hatch_collision: CollisionShape3D
var _intercom_panel: PanelContainer
var _intercom_input: LineEdit
var _inventory_panel: PanelContainer
var _inventory_list: VBoxContainer
var _inventory_hand_lbl: Label
var _inventory_button: Button
var _guitar_hint_lbl: Label
var _held_guitar: Node3D
var _kiosk_panel: PanelContainer
var _kiosk_list: VBoxContainer
var _kiosk_money_lbl: Label
var _bus_t: float = 0.0
var _joy_id: int = -1
var _joy_orig: Vector2 = Vector2.ZERO
var _look_id: int = -1
var _top_lbl: Label
var _prompt_lbl: Label
var _toast_lbl: Label
var _toast_t: float = 0.0
var _environment: Environment
var _admin_box: PanelContainer
var _admin_in: LineEdit
var _admin_tools: VBoxContainer

func _ready() -> void:
    _build_env()
    _build_world()
    player = PlayerController.new()
    add_child(player)
    _build_hud()
    _audit_scene_meshes(self)
    AudioManager.start_ambience()
    GameState.notify("Ларёк 1992 · Build 248 (Godot 4.3 Android)", 4.0)

func _audit_scene_meshes(root: Node) -> void:
    for child in root.get_children():
        if child is MeshInstance3D and child.mesh == null:
            push_warning("Removed empty mesh node: " + str(child.get_path()))
            root.remove_child(child)
            child.free()
        else:
            _audit_scene_meshes(child)

func _build_env() -> void:
    var sun := DirectionalLight3D.new()
    sun.rotation_degrees = Vector3(-42, 28, 0)
    sun.shadow_enabled = true
    add_child(sun)
    var we := WorldEnvironment.new()
    var env := Environment.new()
    _environment = env
    var sky := Sky.new()
    sky.sky_material = ProceduralSkyMaterial.new()
    env.background_mode = Environment.BG_SKY
    env.sky = sky
    env.fog_enabled = true
    env.fog_density = 0.004
    we.environment = env
    add_child(we)

func _box(sz: Vector3, pos: Vector3, col: Color) -> StaticBody3D:
    var sb := StaticBody3D.new()
    sb.position = pos
    var cs := CollisionShape3D.new()
    var bs := BoxShape3D.new()
    bs.size = sz
    cs.shape = bs
    sb.add_child(cs)
    var mi := MeshInstance3D.new()
    var bm := BoxMesh.new()
    bm.size = sz
    mi.mesh = bm
    mi.material_override = AssetRegistry.make_mat(col)
    sb.add_child(mi)
    return sb

func _visual_box(sz: Vector3, pos: Vector3, col: Color, parent: Node3D = null) -> MeshInstance3D:
    var mesh_instance := MeshInstance3D.new()
    var box_mesh := BoxMesh.new()
    box_mesh.size = sz
    mesh_instance.mesh = box_mesh
    mesh_instance.position = pos
    mesh_instance.material_override = AssetRegistry.make_mat(col)
    if parent == null:
        add_child(mesh_instance)
    else:
        parent.add_child(mesh_instance)
    return mesh_instance

func _label3d(parent: Node3D, value: String, pos: Vector3, size: float = 0.12, color: Color = Color.WHITE) -> void:
    var plaque := MeshInstance3D.new()
    var plaque_mesh := BoxMesh.new()
    plaque_mesh.size = Vector3(maxf(0.18, float(value.length()) * size * 0.58), size * 0.46, 0.025)
    plaque.mesh = plaque_mesh
    plaque.position = pos
    plaque.material_override = AssetRegistry.make_mat(color)
    parent.add_child(plaque)

func _build_city_roads() -> void:
    var snow_color := Color(0.79, 0.84, 0.88)
    var asphalt := Color(0.19, 0.21, 0.23)
    var sidewalk := Color(0.49, 0.52, 0.53)
    _visual_box(Vector3(960,0.3,680),Vector3(-70,-0.18,45),snow_color)
    _visual_box(Vector3(640,0.03,11),Vector3(-50,0.005,8.4),asphalt)
    _visual_box(Vector3(340,0.03,11),Vector3(30,0.005,89.5),asphalt)
    _visual_box(Vector3(520,0.03,10),Vector3(90,0.005,61.6),asphalt)
    _visual_box(Vector3(220,0.04,3.6),Vector3(0,0.02,3.4),sidewalk)
    _visual_box(Vector3(120,0.04,3.4),Vector3(42,0.02,66.2),sidewalk)
    var brick := Color(0.49,0.51,0.52)
    var roof := Color(0.27,0.28,0.30)
    _visual_box(Vector3(7.8,12.5,16.8),Vector3(30.9,6.25,75.6),brick)
    _visual_box(Vector3(7.4,12.5,16.8),Vector3(53.3,6.25,75.6),brick)
    _visual_box(Vector3(13,0.14,10),Vector3(42,12.82,79),roof)
    _visual_box(Vector3(13.1,0.06,10.1),Vector3(42,12.92,79),snow_color)
    for i in range(10):
        var tree := AssetRegistry.instantiate_model("tree.glb", self)
        if tree != null:
            var x := -72.0 + float(i) * 31.0
            tree.position = Vector3(x, 0.0, -8.0 if i % 2 == 0 else 25.0)
            tree.scale = Vector3.ONE * (0.8 + float(i % 3) * 0.18)
    for i in range(8):
        var bush := AssetRegistry.instantiate_model("bush.glb", self)
        if bush != null:
            bush.position = Vector3(-40.0 + float(i) * 28.0, 0.0, 17.0)
    var car_data := [
        {"model":"vaz2101.glb","pos":Vector3(26.0,0.0,13.4),"rot":PI},
        {"model":"vaz2107.glb","pos":Vector3(-18.0,0.0,3.1),"rot":0.0},
        {"model":"bmw733i.glb","pos":Vector3(34.0,0.0,3.0),"rot":PI}
    ]
    for car in car_data:
        var vehicle := AssetRegistry.instantiate_model(str(car.model), self)
        if vehicle != null:
            vehicle.position = car.pos
            vehicle.rotation.y = float(car.rot)

func _build_kiosk() -> void:
    var root := Node3D.new()
    root.name = "Киоск Союзпечать"
    add_child(root)
    var outer := Color(0.09,0.26,0.45)
    var inner := Color(0.72,0.68,0.58)
    var floor_color := Color(0.40,0.31,0.21)
    var metal := Color(0.53,0.55,0.56)
    _visual_box(Vector3(3.0,0.04,2.4),Vector3(0,0.02,0),floor_color,root)
    _visual_box(Vector3(1.9,2.5,0.06),Vector3(-0.55,1.25,-1.2),outer,root)
    _visual_box(Vector3(0.3,2.5,0.06),Vector3(1.35,1.25,-1.2),outer,root)
    _visual_box(Vector3(0.06,2.5,2.4),Vector3(-1.5,1.25,0),outer,root)
    _visual_box(Vector3(0.06,2.5,2.4),Vector3(1.5,1.25,0),outer,root)
    _visual_box(Vector3(3.0,1.0,0.06),Vector3(0,0.5,1.2),inner,root)
    _visual_box(Vector3(3.0,0.36,0.06),Vector3(0,2.32,1.2),outer,root)
    _visual_box(Vector3(3.42,0.1,2.85),Vector3(0,2.55,0.08),metal,root)
    _visual_box(Vector3(3.44,0.06,2.86),Vector3(0,2.63,0.08),Color(0.93,0.96,1.0),root)
    for i in range(8):
        var stripe := outer if i % 2 == 0 else Color(0.94,0.93,0.88)
        _visual_box(Vector3(0.31,1.75,0.02),Vector3(-1.36 + float(i)*0.39,1.58,-1.24),stripe,root)
    _visual_box(Vector3(2.9,0.1,0.52),Vector3(0,1.0,1.06),Color(0.44,0.29,0.16),root)
    _visual_box(Vector3(0.92,0.33,0.012),Vector3(0,1.19,1.23),Color(0.60,0.74,0.80),root)
    _visual_box(Vector3(0.8,2.04,0.05),Vector3(0.8,1.02,-1.21),Color(0.35,0.29,0.20),root)
    _visual_box(Vector3(1.78,0.30,0.08),Vector3(0,2.9,0.7),Color(0.08,0.26,0.46),root)
    _label3d(root,"СОЮЗПЕЧАТЬ",Vector3(0,2.88,0.76),0.14,Color(0.98,0.97,0.93))
    _label3d(root,"ЛАРЁК · 24 ЧАСА",Vector3(0,3.05,1.23),0.10,Color(1.0,0.22,0.60))
    _kiosk_lamp = OmniLight3D.new()
    _kiosk_lamp.position = Vector3(0.0,2.30,0.45)
    _kiosk_lamp.light_color = Color(1.0,0.78,0.52)
    _kiosk_lamp.light_energy = 2.2
    _kiosk_lamp.omni_range = 7.0
    _kiosk_lamp.shadow_enabled = false
    _kiosk_lamp.visible = false
    root.add_child(_kiosk_lamp)
    var kiosk_bulb := MeshInstance3D.new()
    var bulb_mesh := SphereMesh.new()
    bulb_mesh.radius = 0.075
    bulb_mesh.height = 0.15
    kiosk_bulb.mesh = bulb_mesh
    kiosk_bulb.position = Vector3(0.0,2.36,0.45)
    var bulb_material := StandardMaterial3D.new()
    bulb_material.albedo_color = Color(1.0,0.83,0.55)
    bulb_material.emission_enabled = true
    bulb_material.emission = Color(1.0,0.63,0.26)
    bulb_material.emission_energy_multiplier = 1.8
    kiosk_bulb.material_override = bulb_material
    root.add_child(kiosk_bulb)
    var radio := AssetRegistry.instantiate_model("radio.glb", root)
    if radio != null:
        radio.position = Vector3(-0.85,1.2,-0.5)
    var counter_actor: StaticBody3D = load("res://scripts/world/kiosk_actor.gd").new()
    counter_actor.position = Vector3(0.0,1.05,1.05)
    var counter_shape := CollisionShape3D.new()
    var counter_box := BoxShape3D.new()
    counter_box.size = Vector3(2.9,0.12,0.52)
    counter_shape.shape = counter_box
    counter_actor.add_child(counter_shape)
    counter_actor.requested.connect(_open_kiosk)
    root.add_child(counter_actor)
func _build_entrance() -> void:
    var panel := Color(0.49,0.51,0.52)
    var steel := Color(0.55,0.58,0.59)
    var dark := Color(0.12,0.13,0.15)
    _visual_box(Vector3(1.4,5.65,0.28),Vector3(35.5,2.82,74.1),panel)
    _visual_box(Vector3(3.75,5.65,0.28),Vector3(39.33,2.82,74.1),panel)
    _visual_box(Vector3(3.55,0.22,1.85),Vector3(36.825,2.96,73.18),panel)
    _visual_box(Vector3(0.34,2.16,0.06),Vector3(36.37,1.08,74.1),steel)
    _visual_box(Vector3(0.91,2.16,0.06),Vector3(36.995,1.08,74.1),steel)
    _visual_box(Vector3(1.25,0.56,0.08),Vector3(36.825,2.46,74.1),dark)
    _visual_box(Vector3(0.16,0.24,0.05),Vector3(38.1,1.5,73.92),Color(0.24,0.26,0.28))
    _label3d(self,"ВИЗИТ · 1992",Vector3(38.1,1.68,73.88),0.04,Color(0.94,0.90,0.78))
    _visual_box(Vector3(0.12,0.14,0.03),Vector3(35.9,1.2,73.92),Color(0.72,0.14,0.11))
    _label3d(self,"ВЫХОД",Vector3(35.9,1.4,73.88),0.04,Color(0.95,0.94,0.90))

func _build_apartment_interior() -> void:
    var wall := Color(0.74,0.69,0.59)
    var tile := Color(0.55,0.72,0.79)
    var paint := Color(0.62,0.66,0.63)
    _visual_box(Vector3(8.4,0.1,9.6),Vector3(45.4,2.55,78.9),Color(0.46,0.32,0.20))
    _visual_box(Vector3(8.4,0.1,9.6),Vector3(45.4,5.6,78.9),paint)
    _visual_box(Vector3(0.14,3.0,9.4),Vector3(44.1,4.1,78.9),wall)
    _visual_box(Vector3(0.14,3.0,9.4),Vector3(49.6,4.1,78.9),wall)
    _visual_box(Vector3(0.14,3.0,3.8),Vector3(42.9,4.1,75.9),tile)
    _visual_box(Vector3(8.4,3.0,0.14),Vector3(45.4,4.1,83.75),wall)
    _visual_box(Vector3(8.4,3.0,0.14),Vector3(45.4,4.1,74.15),wall)
    _visual_box(Vector3(0.58,0.9,0.58),Vector3(41.62,3.05,77.1),Color(0.82,0.82,0.78))
    _visual_box(Vector3(1.3,0.8,0.8),Vector3(43.2,3.0,76.5),Color(0.52,0.34,0.18))
    _visual_box(Vector3(1.3,0.5,2.0),Vector3(47.9,2.85,81.6),Color(0.52,0.46,0.40))
    _visual_box(Vector3(1.2,0.76,0.62),Vector3(48.4,2.98,74.9),Color(0.44,0.26,0.14))
    _visual_box(Vector3(3.2,0.02,2.4),Vector3(46.9,2.62,78.4),Color(0.52,0.20,0.18))
    var chair := AssetRegistry.instantiate_model("chair.glb", self)
    if chair != null:
        chair.position = Vector3(47.2,2.6,75.6)
    var old_chair := AssetRegistry.instantiate_model("chair_old.glb", self)
    if old_chair != null:
        old_chair.position = Vector3(48.2,2.6,80.8)

func _build_fridge() -> void:
    var actor: StaticBody3D = load("res://scripts/world/fridge_actor.gd").new()
    actor.position = Vector3(42.1, 2.6, 76.2)
    var collider := CollisionShape3D.new()
    var collider_shape := BoxShape3D.new()
    collider_shape.size = Vector3(0.72, 1.42, 0.66)
    collider.position.y = 0.71
    collider.shape = collider_shape
    actor.add_child(collider)
    _visual_box(Vector3(0.64,1.32,0.07),Vector3(0,0.69,-0.245),Color(0.66,0.68,0.67),actor)
    _visual_box(Vector3(0.07,1.32,0.56),Vector3(-0.285,0.69,0),Color(0.66,0.68,0.67),actor)
    _visual_box(Vector3(0.07,1.32,0.56),Vector3(0.285,0.69,0),Color(0.66,0.68,0.67),actor)
    _visual_box(Vector3(0.52,0.10,0.48),Vector3(0,1.34,0),Color(0.53,0.55,0.55),actor)
    _visual_box(Vector3(0.50,0.06,0.46),Vector3(0,0.08,0),Color(0.46,0.48,0.48),actor)
    _fridge_door_pivot = Node3D.new()
    _fridge_door_pivot.position = Vector3(0.32,0.0,0.29)
    actor.add_child(_fridge_door_pivot)
    _visual_box(Vector3(0.64,1.30,0.13),Vector3(-0.32,0.69,0),Color(0.78,0.80,0.79),_fridge_door_pivot)
    _visual_box(Vector3(0.54,0.06,0.02),Vector3(-0.32,1.18,0.075),Color(0.55,0.58,0.57),_fridge_door_pivot)
    _visual_box(Vector3(0.035,0.42,0.045),Vector3(-0.08,0.70,0.09),Color(0.28,0.30,0.30),_fridge_door_pivot)
    _visual_box(Vector3(0.035,0.42,0.045),Vector3(-0.08,1.05,0.09),Color(0.28,0.30,0.30),_fridge_door_pivot)
    _visual_box(Vector3(0.12,0.025,0.035),Vector3(-0.08,0.87,0.10),Color(0.24,0.25,0.25),_fridge_door_pivot)
    _fridge_freezer_pivot = Node3D.new()
    _fridge_freezer_pivot.position = Vector3(0.32,1.02,0.31)
    actor.add_child(_fridge_freezer_pivot)
    _visual_box(Vector3(0.62,0.28,0.10),Vector3(-0.31,0.14,0),Color(0.73,0.75,0.74),_fridge_freezer_pivot)
    _visual_box(Vector3(0.08,0.025,0.035),Vector3(-0.10,0.14,0.07),Color(0.30,0.31,0.31),_fridge_freezer_pivot)
    _visual_box(Vector3(0.50,0.02,0.42),Vector3(0,0.42,0.0),Color(0.88,0.89,0.87),actor)
    _visual_box(Vector3(0.50,0.02,0.42),Vector3(0,0.75,0.0),Color(0.88,0.89,0.87),actor)
    _visual_box(Vector3(0.50,0.02,0.42),Vector3(0,1.05,0.0),Color(0.88,0.89,0.87),actor)
    _label3d(actor,"ЗИЛ · МОСКВА",Vector3(0,1.02,0.30),0.065,Color(0.22,0.24,0.24))
    _fridge_light = OmniLight3D.new()
    _fridge_light.position = Vector3(0,1.0,0.20)
    _fridge_light.light_color = Color(1.0,0.88,0.64)
    _fridge_light.light_energy = 0.8
    _fridge_light.omni_range = 1.6
    _fridge_light.visible = false
    actor.add_child(_fridge_light)
    actor.requested.connect(_toggle_fridge)
    add_child(actor)

func _toggle_fridge() -> void:
    var opened: bool = GameState.fridge.toggle_door()
    GameState.notify("Холодильник ЗИЛ: " + ("открыт" if opened else "закрыт") + " · %.1f °C" % GameState.fridge.chamber_temp, 2.0)

func _build_doors() -> void:
    _apartment_door_actor = load("res://scripts/world/door_actor.gd").new()
    _apartment_door_actor.position = Vector3(41.22,2.6,81.92)
    _apartment_door_actor.prompt_text = "Закрыть дверь квартиры" if GameState.doors.apartment_door_open else "Открыть дверь квартиры"
    _apartment_door_pivot = Node3D.new()
    _apartment_door_pivot.position = Vector3(-0.45,0.0,0.0)
    _apartment_door_actor.add_child(_apartment_door_pivot)
    _apartment_door_actor.require_handle = true
    _apartment_door_actor.handle_pivot = _apartment_door_pivot
    _apartment_door_actor.handle_local_position = Vector3(0.78,1.05,0.06)
    _visual_box(Vector3(0.9,2.1,0.075),Vector3(0.45,1.05,0),Color(0.36,0.23,0.15),_apartment_door_pivot)
    _visual_box(Vector3(0.055,0.65,0.035),Vector3(0.78,1.05,0.06),Color(0.72,0.62,0.36),_apartment_door_pivot)
    var apartment_collision := CollisionShape3D.new()
    var apartment_shape := BoxShape3D.new()
    apartment_shape.size = Vector3(0.9,2.1,0.12)
    apartment_collision.shape = apartment_shape
    apartment_collision.position = Vector3(0.45,1.05,0)
    _apartment_door_pivot.add_child(apartment_collision)
    _apartment_door_actor.requested.connect(_toggle_apartment_door)
    add_child(_apartment_door_actor)

    _entrance_door_actor = load("res://scripts/world/door_actor.gd").new()
    _entrance_door_actor.position = Vector3(36.825,0.0,74.1)
    _entrance_door_actor.prompt_text = "Закрыть дверь подъезда" if GameState.doors.entrance_door_open else "Домофон разблокирует вход"
    _entrance_door_pivot = Node3D.new()
    _entrance_door_pivot.position = Vector3(-0.45,0.0,0.0)
    _entrance_door_actor.add_child(_entrance_door_pivot)
    _entrance_door_actor.require_handle = true
    _entrance_door_actor.handle_pivot = _entrance_door_pivot
    _entrance_door_actor.handle_local_position = Vector3(0.78,1.05,0.06)
    _visual_box(Vector3(0.9,2.1,0.075),Vector3(0.45,1.05,0),Color(0.35,0.38,0.39),_entrance_door_pivot)
    _visual_box(Vector3(0.055,0.65,0.035),Vector3(0.78,1.05,0.06),Color(0.72,0.62,0.36),_entrance_door_pivot)
    var entrance_collision := CollisionShape3D.new()
    var entrance_shape := BoxShape3D.new()
    entrance_shape.size = Vector3(0.9,2.1,0.12)
    entrance_collision.shape = entrance_shape
    entrance_collision.position = Vector3(0.45,1.05,0)
    _entrance_door_pivot.add_child(entrance_collision)
    _entrance_door_actor.requested.connect(_toggle_entrance_door)
    add_child(_entrance_door_actor)

    var intercom: Variant = load("res://scripts/world/door_actor.gd").new()
    intercom.position = Vector3(38.1,1.5,73.92)
    intercom.blocks_player = false
    intercom.prompt_text = "Домофон · ввести код"
    var intercom_shape := CollisionShape3D.new()
    var intercom_box := BoxShape3D.new()
    intercom_box.size = Vector3(0.26,0.38,0.12)
    intercom_shape.shape = intercom_box
    intercom.add_child(intercom_shape)
    intercom.requested.connect(_open_intercom)
    add_child(intercom)

    var exit_button: Variant = load("res://scripts/world/door_actor.gd").new()
    exit_button.position = Vector3(35.9,1.2,73.92)
    exit_button.blocks_player = false
    exit_button.prompt_text = "Нажать кнопку выхода"
    var exit_shape := CollisionShape3D.new()
    var exit_box := BoxShape3D.new()
    exit_box.size = Vector3(0.22,0.22,0.12)
    exit_shape.shape = exit_box
    exit_button.add_child(exit_shape)
    exit_button.requested.connect(_press_exit_button)
    add_child(exit_button)

func _toggle_apartment_door() -> void:
    if GameState.doors.apartment_door_open:
        GameState.doors.close_apartment_door(false)
        _apartment_door_actor.prompt_text = "Открыть дверь квартиры"
        return
    if GameState.doors.try_open_apartment(GameState.inventory.hand == "key_apartment"):
        _apartment_door_actor.prompt_text = "Закрыть дверь квартиры"
    else:
        GameState.notify("Возьмите ключ от квартиры в инвентаре", 2.0)

func _toggle_entrance_door() -> void:
    if GameState.doors.entrance_door_open:
        GameState.doors.close_entrance()
        _entrance_door_actor.prompt_text = "Открыть дверь подъезда"
        return
    if GameState.doors.try_open_entrance(false):
        _entrance_door_actor.prompt_text = "Закрыть дверь подъезда"
        AudioManager.play_3d("stuk.mp3", Vector3(36.825,1.0,74.1), -8.0)
    else:
        GameState.notify("Сначала наберите код 1992 на домофоне", 2.0)

func _open_intercom() -> void:
    _intercom_panel.visible = true
    _intercom_input.grab_focus()

func _submit_intercom() -> void:
    if GameState.doors.submit_intercom(_intercom_input.text):
        if GameState.doors.try_open_entrance(false):
            _entrance_door_actor.prompt_text = "Закрыть дверь подъезда"
            AudioManager.play_3d("stuk.mp3", Vector3(36.825,1.0,74.1), -8.0)
            GameState.notify("Домофон: доступ разрешён", 2.0)
            _intercom_panel.visible = false
            _intercom_input.clear()
    else:
        GameState.notify("Неверный код домофона", 2.0)

func _press_exit_button() -> void:
    GameState.doors.press_exit_button()
    AudioManager.play_3d("stuk.mp3", Vector3(35.9,1.2,73.92), -6.0)
    if GameState.doors.try_open_entrance(true):
        _entrance_door_actor.prompt_text = "Закрыть дверь подъезда"
        AudioManager.play_3d("stuk.mp3", Vector3(36.825,1.0,74.1), -8.0)
        GameState.notify("Кнопка выхода нажата", 1.5)

func _build_ladder() -> void:
    var ladder_root := Node3D.new()
    ladder_root.position = Vector3(40.7,2.6,74.8)
    add_child(ladder_root)
    _visual_box(Vector3(0.08,10.92,0.08),Vector3(-0.35,5.46,0.0),Color(0.28,0.30,0.31),ladder_root)
    _visual_box(Vector3(0.08,10.92,0.08),Vector3(0.35,5.46,0.0),Color(0.28,0.30,0.31),ladder_root)
    for rung in range(36):
        var rung_y := 0.18 + float(rung) * 0.30
        if rung_y > 10.75:
            break
        _visual_box(Vector3(0.72,0.05,0.06),Vector3(0.0,rung_y,0.0),Color(0.48,0.49,0.50),ladder_root)

    _roof_hatch_pivot = Node3D.new()
    _roof_hatch_pivot.position = Vector3(40.0,12.86,74.15)
    add_child(_roof_hatch_pivot)
    _visual_box(Vector3(1.4,0.08,1.2),Vector3(0.7,0.0,0.6),Color(0.30,0.25,0.19),_roof_hatch_pivot)

    _ladder_base_actor = load("res://scripts/world/door_actor.gd").new()
    _ladder_base_actor.position = Vector3(40.7,3.2,74.8)
    _ladder_base_actor.blocks_player = false
    _ladder_base_actor.prompt_text = "Влезть на лестницу"
    _ladder_base_actor.interaction_range = 1.5
    var base_shape := CollisionShape3D.new()
    var base_box := BoxShape3D.new()
    base_box.size = Vector3(0.9,1.0,0.9)
    base_shape.shape = base_box
    _ladder_base_actor.add_child(base_shape)
    _ladder_base_actor.requested.connect(_enter_ladder)
    add_child(_ladder_base_actor)

    _ladder_top_actor = load("res://scripts/world/door_actor.gd").new()
    _ladder_top_actor.position = Vector3(40.7,13.52,74.8)
    _ladder_top_actor.blocks_player = false
    _ladder_top_actor.prompt_text = "Выйти на крышу"
    _ladder_top_actor.interaction_range = 2.0
    var top_shape := CollisionShape3D.new()
    var top_box := BoxShape3D.new()
    top_box.size = Vector3(0.9,0.8,0.9)
    top_shape.shape = top_box
    _ladder_top_actor.add_child(top_shape)
    _ladder_top_actor.requested.connect(_exit_ladder_to_roof)
    add_child(_ladder_top_actor)

    _roof_hatch_actor = load("res://scripts/world/door_actor.gd").new()
    _roof_hatch_actor.position = Vector3(40.7,12.86,74.75)
    _roof_hatch_actor.blocks_player = false
    _roof_hatch_actor.prompt_text = "Открыть люк крыши"
    _roof_hatch_actor.interaction_range = 2.0
    _roof_hatch_collision = CollisionShape3D.new()
    var hatch_box := BoxShape3D.new()
    hatch_box.size = Vector3(1.4,0.12,1.2)
    _roof_hatch_collision.shape = hatch_box
    _roof_hatch_actor.add_child(_roof_hatch_collision)
    _roof_hatch_actor.requested.connect(_toggle_roof_hatch)
    add_child(_roof_hatch_actor)

    _roof_exit_actor = load("res://scripts/world/door_actor.gd").new()
    _roof_exit_actor.position = Vector3(40.7,14.52,75.95)
    _roof_exit_actor.blocks_player = false
    _roof_exit_actor.prompt_text = "Спуститься к лестнице"
    _roof_exit_actor.interaction_range = 2.0
    var roof_exit_shape := CollisionShape3D.new()
    var roof_exit_box := BoxShape3D.new()
    roof_exit_box.size = Vector3(0.9,0.9,0.9)
    roof_exit_shape.shape = roof_exit_box
    _roof_exit_actor.add_child(roof_exit_shape)
    _roof_exit_actor.requested.connect(_reenter_ladder)
    add_child(_roof_exit_actor)

func _enter_ladder() -> void:
    if GameState.rope.is_attached:
        if GameState.rope.at_bottom:
            GameState.rope.detach()
            player.global_position = Vector3(40.7,2.7,74.8)
        else:
            GameState.notify("Продолжайте подъём или спуск по лестнице", 1.5)
        return
    GameState.rope.attach(0.0,GameState.rope.max_height)
    player.global_position = Vector3(40.7,2.6,74.8)
    player.velocity = Vector3.ZERO
    GameState.notify("Лестница: вверх / вниз или W / S", 2.0)

func _exit_ladder_to_roof() -> void:
    if not GameState.rope.hatch_open:
        GameState.notify("Люк крыши закрыт", 2.0)
        return
    if not GameState.rope.is_attached or GameState.rope.height < GameState.rope.max_height - 0.01:
        GameState.notify("Сначала поднимитесь по лестнице до конца", 2.0)
        return
    GameState.rope.detach()
    player.global_position = Vector3(40.7,13.0,75.95)
    player.velocity = Vector3.ZERO

func _reenter_ladder() -> void:
    if GameState.rope.is_attached:
        if GameState.rope.at_top:
            GameState.rope.detach()
            player.global_position = Vector3(40.7,13.0,75.95)
        else:
            GameState.notify("Вы уже на лестнице", 1.5)
        return
    GameState.rope.attach_at_top(0.0,GameState.rope.max_height)
    player.global_position = Vector3(40.7,2.6 + GameState.rope.height,74.8)
    player.velocity = Vector3.ZERO

func _toggle_roof_hatch() -> void:
    if GameState.rope.hatch_open:
        if GameState.rope.height > 10.26:
            GameState.notify("Нельзя закрыть люк, пока вы наверху", 2.0)
            return
        GameState.rope.toggle_hatch()
        GameState.rope.max_height = 10.26
    else:
        GameState.rope.toggle_hatch()
        GameState.rope.max_height = 10.92
    _roof_hatch_pivot.rotation.x = PI * 0.5 if GameState.rope.hatch_open else 0.0
    _roof_hatch_actor.prompt_text = "Закрыть люк крыши" if GameState.rope.hatch_open else "Открыть люк крыши"
    AudioManager.play_3d("stuk.mp3",Vector3(40.7,12.86,74.75),-8.0)

func _build_world() -> void:
    add_child(_box(Vector3(1000, 1, 720), Vector3(0, -0.5, 0), Color(0.76, 0.78, 0.81)))
    _build_city_roads()
    _build_kiosk()
    _build_entrance()
    _build_doors()
    _build_ladder()
    _build_apartment_interior()
    _build_fridge()
    add_child(_box(Vector3(7.6, 0.2, 6.4), Vector3(42.8, 2.5, 77.2), Color(0.48, 0.36, 0.25)))
    var apt := AssetRegistry.instantiate_model("apartment.glb", self)
    if apt != null:
        apt.position = Vector3(45.4, 2.6, 79.0)
    var tv := AssetRegistry.instantiate_model("rubin.glb", self)
    if tv != null:
        tv.position = Vector3(44.63, 3.45, 75.75)
    var rad := AssetRegistry.instantiate_model("radio.glb", self)
    if rad != null:
        rad.position = Vector3(48.55, 3.42, 76.40)
    var phone := AssetRegistry.instantiate_model("phone.glb", self)
    if phone != null:
        phone.position = Vector3(47.95, 3.50, 82.30)
    var alarm := AssetRegistry.instantiate_model("vityaz.glb", self)
    if alarm != null:
        alarm.position = Vector3(48.10, 3.38, 76.40)
    var kl := OmniLight3D.new()
    kl.position = Vector3(0, 2.45, 1.6)
    kl.light_color = Color(1.0, 0.90, 0.65)
    kl.light_energy = 2.4
    kl.omni_range = 12.0
    add_child(kl)
    var stop_data := [
        {"id":"kiosk","x":8.0,"z":3.55,"rot":-PI/2.0},
        {"id":"factory","x":219.0,"z":-0.85,"rot":-PI/2.0},
        {"id":"bakery_return","x":174.55,"z":29.6,"rot":PI},
        {"id":"sizo","x":55.45,"z":89.5,"rot":0.0},
        {"id":"rovd","x":-30.0,"z":66.5,"rot":PI/2.0},
        {"id":"kiosk_return","x":21.0,"z":66.5,"rot":PI/2.0},
        {"id":"lvz_return","x":68.55,"z":46.5,"rot":PI},
        {"id":"garages","x":36.0,"z":3.55,"rot":-PI/2.0}
    ]
    for stop_info in stop_data:
        var shelter := AssetRegistry.instantiate_model("busstop.glb", self)
        if shelter != null:
            shelter.position = Vector3(float(stop_info.x), 0.0, float(stop_info.z))
            shelter.rotation.y = float(stop_info.rot)
    _build_bus_route()
    _spawn_npcs()

func _spawn_npcs() -> void:
    var roster := [
        {"id":"Anna","name":"Анна","dialog":"dialog_Anna","model":"npc_x_woman_w1.glb","x":8.0,"z":12.0,"route":[Vector3(8,0,12),Vector3(12,0,8.4)]},
        {"id":"Galina","name":"Галина","dialog":"dialog_Galina","model":"npc_x_woman_w2.glb","x":203.0,"z":-28.6},
        {"id":"Elena","name":"Елена","dialog":"dialog_Elena","model":"npc_x_woman_w3.glb","x":159.8,"z":29.8},
        {"id":"Irina","name":"Ирина","dialog":"dialog_Irina","model":"npc_x_girl_w1.glb","x":21.0,"z":64.0},
        {"id":"lvz_petrovich","name":"Петрович","dialog":"factory_lvz","model":"npc_x_man_w1.glb","x":63.6,"z":46.5},
        {"id":"fw_meat_1","name":"Рабочий мясокомбината","dialog":"factory_meat","model":"steelworker.glb","x":219.0,"z":3.4},
        {"id":"fw_meat_2","name":"Рабочий мясокомбината","dialog":"factory_meat","model":"npc_x_man_w2.glb","x":214.0,"z":5.0},
        {"id":"fw_meat_3","name":"Рабочий мясокомбината","dialog":"factory_meat","model":"npc_x_man_w3.glb","x":224.0,"z":4.0},
        {"id":"fw_meat_4","name":"Рабочий мясокомбината","dialog":"factory_meat","model":"npc_x_man_w1.glb","x":226.0,"z":-2.0},
        {"id":"fw_bread_1","name":"Рабочий хлебозавода","dialog":"factory_bread","model":"npc_x_man_w2.glb","x":169.6,"z":30.8},
        {"id":"fw_bread_2","name":"Рабочий хлебозавода","dialog":"factory_bread","model":"npc_x_man_w3.glb","x":175.0,"z":35.0},
        {"id":"fw_lvz_1","name":"Рабочий ЛВЗ","dialog":"factory_lvz","model":"npc_x_man_w1.glb","x":63.6,"z":50.0},
        {"id":"fw_lvz_2","name":"Рабочий ЛВЗ","dialog":"factory_lvz","model":"npc_x_man_w2.glb","x":68.5,"z":46.5},
        {"id":"mihalych","name":"Михалыч","dialog":"reg_mihalych","model":"npc_x_grandpa_w1.glb","x":36.0,"z":8.0},
        {"id":"olya","name":"Оля","dialog":"reg_olya","model":"npc_x_woman_w1.glb","x":10.0,"z":14.0},
        {"id":"serega","name":"Серёга","dialog":"reg_serega","model":"npc_x_man_w2.glb","x":4.0,"z":14.0},
        {"id":"nyura","name":"Нюра","dialog":"reg_nyura","model":"npc_x_grandma_w1.glb","x":12.0,"z":10.0,"route":[Vector3(12,0,10),Vector3(4,0,14)]},
        {"id":"marat","name":"Марат","dialog":"dialog_marat","model":"npc_x_marat.glb","x":36.0,"z":4.0}
    ]
    for info in roster:
        var actor := NpcActor.new()
        var route: Array[Vector3] = []
        for p in info.get("route", []):
            route.append(p)
        actor.configure(str(info.id), str(info.name), str(info.dialog), str(info.model), route)
        actor.position = Vector3(float(info.x), 0.0, float(info.z))
        actor.spoken.connect(_on_npc_spoken)
        add_child(actor)
        _npc_actors.append(actor)

func _on_npc_spoken(npc_name: String, dialogue_id: String, line: String) -> void:
    _dialog_name.text = npc_name + " · " + dialogue_id
    _dialog_text.text = "«" + line + "»"
    _dialog_box.visible = true

func _close_dialog() -> void:
    _dialog_box.visible = false

func _start_guitar() -> void:
    if _held_guitar != null:
        _held_guitar.queue_free()
        _held_guitar = null
    if player == null or player.camera == null:
        return
    _held_guitar = AssetRegistry.instantiate_model("guitar.glb", player.camera)
    if _held_guitar != null:
        _held_guitar.position = Vector3(0.34,-0.38,-0.58)
        _held_guitar.rotation = Vector3(0.12,0.25,0.08)
        _held_guitar.scale = Vector3.ONE * 0.42

func _stop_guitar() -> void:
    if _held_guitar != null:
        _held_guitar.queue_free()
        _held_guitar = null

func _sync_guitar_state() -> void:
    if GameState.is_playing_guitar:
        _start_guitar()
    else:
        _stop_guitar()
    if _inventory_button != null:
        _inventory_button.visible = not GameState.is_playing_guitar

func _toggle_guitar() -> void:
    if GameState.is_playing_guitar:
        GameState.inventory.clear_hand()
        GameState.is_playing_guitar = false
        GameState.guitar_hint_timer = 0.0
        _stop_guitar()
    else:
        _equip_inventory_item("guitar")
    _refresh_inventory()

func _open_inventory() -> void:
    _refresh_inventory()
    _inventory_panel.visible = true

func _close_inventory() -> void:
    _inventory_panel.visible = false

func _item_title(id: String) -> String:
    match id:
        "key_apartment": return "Ключ от квартиры"
        "key_entrance": return "Ключ от подъезда"
        "guitar": return "Гитара"
        "cig": return "Сигареты"
        "gun": return "Пистолет"
        "phone": return "Телефон"
        "flashlight": return "Фонарик"
        "books": return "Книги"
        "chair": return "Стул"
        "lamp": return "Лампа"
        "tv": return "Телевизор"
        "alarm": return "Будильник"
        _: return id

func _refresh_inventory() -> void:
    if _inventory_list == null:
        return
    for child in _inventory_list.get_children():
        _inventory_list.remove_child(child)
        child.queue_free()
    var hand_id: String = GameState.inventory.hand
    _inventory_hand_lbl.text = "В руках: " + (_item_title(hand_id) if not hand_id.is_empty() else "ничего")
    if GameState.inventory.counts.is_empty():
        var empty_label := Label.new()
        empty_label.text = "Инвентарь пуст"
        _inventory_list.add_child(empty_label)
        return
    for raw_id in GameState.inventory.counts:
        var id := str(raw_id)
        var row := HBoxContainer.new()
        var title := Label.new()
        title.text = "%s × %d" % [_item_title(id), GameState.inventory.count(id)]
        title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
        row.add_child(title)
        var equip_button := Button.new()
        equip_button.text = "Взять"
        equip_button.pressed.connect(_equip_inventory_item.bind(id))
        row.add_child(equip_button)
        var drop_button := Button.new()
        drop_button.text = "Выбросить"
        drop_button.pressed.connect(_drop_inventory_item.bind(id))
        row.add_child(drop_button)
        _inventory_list.add_child(row)

func _equip_inventory_item(id: String) -> void:
    if GameState.inventory.try_equip(id):
        GameState.is_playing_guitar = id == "guitar"
        GameState.guitar_hint_timer = 3.0 if GameState.is_playing_guitar else 0.0
        if GameState.is_playing_guitar:
            _inventory_panel.visible = false
            _start_guitar()
        else:
            _stop_guitar()
        GameState.notify("В руках: " + _item_title(id), 1.5)
        _refresh_inventory()

func _drop_inventory_item(id: String) -> void:
    if GameState.inventory.remove(id, 1):
        if id == "guitar":
            GameState.is_playing_guitar = false
            GameState.guitar_hint_timer = 0.0
            _stop_guitar()
        GameState.notify("Выброшено: " + _item_title(id), 1.5)
        _refresh_inventory()

func _clear_inventory_hand() -> void:
    GameState.inventory.clear_hand()
    GameState.is_playing_guitar = false
    GameState.guitar_hint_timer = 0.0
    _stop_guitar()
    _refresh_inventory()

func _open_kiosk() -> void:
    _refresh_kiosk_panel()
    _kiosk_panel.visible = true

func _close_kiosk() -> void:
    _kiosk_panel.visible = false

func _refresh_kiosk_panel() -> void:
    if _kiosk_list == null:
        return
    for child in _kiosk_list.get_children():
        child.queue_free()
    _kiosk_money_lbl.text = "Наличные: %d ₽" % GameState.economy.money
    for raw_id in GoodsCatalog.ALL:
        var id := str(raw_id)
        var good: Dictionary = GoodsCatalog.ALL[id]
        var row := HBoxContainer.new()
        var title := Label.new()
        title.text = "%s · остаток %d · закупка %d ₽ · розница %d ₽" % [str(good.name), GameState.economy.quantity(id), GameState.economy.wholesale_price(id), GameState.economy.retail_price(id)]
        title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
        row.add_child(title)
        var buy_button := Button.new()
        buy_button.text = "Закупить +5"
        buy_button.pressed.connect(_buy_stock.bind(id))
        row.add_child(buy_button)
        var sell_button := Button.new()
        sell_button.text = "Продать 1"
        sell_button.pressed.connect(_sell_stock.bind(id))
        row.add_child(sell_button)
        _kiosk_list.add_child(row)

func _buy_stock(id: String) -> void:
    var result: Dictionary = GameState.economy.restock(id, 5, true)
    if not result.ok:
        GameState.notify("Не удалось закупить товар: " + str(result.reason), 2.0)
        return
    GameState._sync_economy_state()
    GameState.state["money"] = GameState.economy.money
    GameState.save_game()
    GameState.notify("Закуплено 5 шт. · %s · −%d ₽" % [str(GoodsCatalog.ALL[id].name), int(result.amount)], 2.0)
    _refresh_kiosk_panel()

func _sell_stock(id: String) -> void:
    var result: Dictionary = GameState.economy.sell_to_customer(id, 1)
    if not result.ok:
        GameState.notify("Нет товара на складе", 1.5)
        return
    GameState._sync_economy_state()
    GameState.state["money"] = GameState.economy.money
    GameState.save_game()
    GameState.notify("Продана 1 шт. · %s · +%d ₽" % [str(GoodsCatalog.ALL[id].name), int(result.amount)], 2.0)
    _refresh_kiosk_panel()

func _build_bus_route() -> void:
    _bus_path = Path3D.new()
    var curve := Curve3D.new()
    curve.bake_interval = 1.0
    var route_points := [
        Vector2(56,8.4),Vector2(34.8,8.4),Vector2(6.8,8.4),Vector2(-74.0,8.4),
        Vector2(-81.0,8.9),Vector2(-84.4,11.2),Vector2(-85.6,15.0),Vector2(-85.6,46.8),
        Vector2(-85.6,56.0),Vector2(-84.2,59.8),Vector2(-80.5,61.6),Vector2(-31.2,61.6),
        Vector2(19.8,61.6),Vector2(40.8,61.6),Vector2(55.0,61.6),Vector2(58.6,63.0),
        Vector2(60.4,66.5),Vector2(60.4,93.8),Vector2(60.4,96.0),Vector2(61.8,99.0),
        Vector2(65.5,99.6),Vector2(164.0,99.6),Vector2(168.2,98.2),Vector2(169.6,94.5),
        Vector2(169.6,30.8),Vector2(169.6,11.5),Vector2(171.0,8.4),Vector2(174.5,7.0),
        Vector2(236.0,7.0),Vector2(240.5,5.2),Vector2(236.0,3.4),Vector2(219.0,3.4),
        Vector2(175.0,3.4),Vector2(170.6,4.8),Vector2(167.6,7.5),Vector2(166.4,11.5),
        Vector2(166.4,55.0),Vector2(165.2,57.6),Vector2(162.0,58.4),Vector2(66.0,58.4),
        Vector2(64.2,56.6),Vector2(63.6,53.0),Vector2(63.6,46.5),Vector2(63.6,16.0),
        Vector2(62.2,11.2),Vector2(59.5,9.0)
    ]
    route_points.append(route_points[0])
    for p in route_points:
        curve.add_point(Vector3(p.x, 0.12, p.y))
    _bus_path.curve = curve
    add_child(_bus_path)
    _bus_follow = PathFollow3D.new()
    _bus_follow.loop = true
    _bus_follow.rotation_mode = PathFollow3D.ROTATION_Y
    _bus_follow.progress = 120.0
    _bus_path.add_child(_bus_follow)
    _bus = _bus_follow
    var vehicle := AssetRegistry.instantiate_model("paz652.glb", _bus_follow)
    if vehicle != null:
        vehicle.position.y = 0.0
    var stop_data := [
        {"pos":Vector2(6.8,8.4),"pocket":-1.85,"axis":"x"},
        {"pos":Vector2(219.0,3.4),"pocket":-1.35,"axis":"x"},
        {"pos":Vector2(169.6,30.8),"pocket":1.75,"axis":"z"},
        {"pos":Vector2(60.4,89.5),"pocket":-1.75,"axis":"z"},
        {"pos":Vector2(-31.2,61.6),"pocket":1.5,"axis":"x"},
        {"pos":Vector2(19.8,61.6),"pocket":1.5,"axis":"x"},
        {"pos":Vector2(63.6,46.5),"pocket":1.75,"axis":"z"},
        {"pos":Vector2(34.8,8.4),"pocket":-1.85,"axis":"x"}
    ]
    var paired_stops: Array[Dictionary] = []
    for stop in stop_data:
        var stop_pos: Vector2 = stop.pos
        var route_offset: float = curve.get_closest_offset(Vector3(stop_pos.x,0.12,stop_pos.y))
        paired_stops.append({"offset":route_offset,"pocket":float(stop.pocket),"pos":stop_pos,"axis":str(stop.axis)})
    paired_stops.sort_custom(func(a: Dictionary, b: Dictionary): return float(a.offset) < float(b.offset))
    for stop in paired_stops:
        var stop_offset: float = float(stop.offset)
        var pocket_offset: float = float(stop.pocket)
        var stop_pos: Vector2 = stop.pos
        var axis: String = str(stop.axis)
        _bus_stop_offsets.append(stop_offset)
        _bus_stop_pocket_offsets.append(pocket_offset)
        var side: Vector3 = curve.sample_baked_with_rotation(stop_offset).basis.x.normalized()
        var pad_pos := Vector3(stop_pos.x,0.055,stop_pos.y) + side * pocket_offset
        var pad_size := Vector3(8.0,0.10,3.8) if axis == "x" else Vector3(3.8,0.10,8.0)
        _visual_box(pad_size,pad_pos,Color(0.13,0.14,0.15),self)
        var stripe_size := Vector3(7.0,0.025,0.07) if axis == "x" else Vector3(0.07,0.025,7.0)
        var stripe_side := side * (pocket_offset + (1.55 if pocket_offset >= 0.0 else -1.55))
        _visual_box(stripe_size,Vector3(stop_pos.x,0.115,stop_pos.y)+stripe_side,Color(0.78,0.72,0.56),self)
    for i in range(_bus_stop_offsets.size()):
        if _bus_stop_offsets[i] > _bus_follow.progress:
            _bus_next_stop = i
            break

func _update_bus(delta: float) -> void:
    if _bus_follow == null or _bus_path == null:
        return
    if _bus_wait > 0.0:
        _bus_follow.h_offset = move_toward(_bus_follow.h_offset, _bus_current_pocket_offset, delta * 2.0)
        _bus_wait = maxf(0.0, _bus_wait - delta)
        return
    var length := _bus_path.curve.get_baked_length()
    if length <= 0.0:
        return
    var target := _bus_stop_offsets[_bus_next_stop]
    var pocket_target := _bus_stop_pocket_offsets[_bus_next_stop]
    var distance_to_stop := fposmod(target - _bus_follow.progress, length)
    if distance_to_stop < 9.0:
        _bus_follow.h_offset = move_toward(_bus_follow.h_offset, pocket_target, delta * 1.8)
    else:
        _bus_follow.h_offset = move_toward(_bus_follow.h_offset, 0.0, delta * 1.8)
    if distance_to_stop <= _bus_speed * delta + 0.35:
        _bus_follow.progress = target
        _bus_current_pocket_offset = pocket_target
        _bus_follow.h_offset = pocket_target
        _bus_wait = 8.0
        _bus_next_stop = (_bus_next_stop + 1) % _bus_stop_offsets.size()
    else:
        _bus_follow.progress = fposmod(_bus_follow.progress + _bus_speed * delta, length)

func _add_btn(parent: Node, label_txt: String, cb: Callable) -> void:
    var b := Button.new()
    b.text = label_txt
    b.pressed.connect(cb)
    parent.add_child(b)

func _interact() -> void:
    if player != null:
        player.interact()

func _toggle_flashlight() -> void:
    if player != null:
        player.flashlight.visible = not player.flashlight.visible
        GameState.notify("Фонарик " + ("включён" if player.flashlight.visible else "выключен"), 1.5)

func _toggle_tv() -> void:
    GameState.state["tv_on"] = not bool(GameState.state["tv_on"])
    GameState.state["tv_channel"] = (int(GameState.state["tv_channel"]) % 10) + 1
    AudioManager.set_tv(Vector3(44.6, 3.35, 75.1), bool(GameState.state["tv_on"]), int(GameState.state["tv_channel"]))
    GameState.notify("ТВ Рубин: канал %d" % int(GameState.state["tv_channel"]), 2.0)

func _toggle_radio() -> void:
    GameState.state["radio_on"] = not bool(GameState.state["radio_on"])
    AudioManager.set_radio(Vector3(40.8, 3.45, 75.0), bool(GameState.state["radio_on"]))

func _do_save() -> void:
    GameState.state["player_position"] = [player.global_position.x, player.global_position.y, player.global_position.z]
    GameState.save_game()

func _do_load() -> void:
    if GameState.load_game():
        var p: Variant = GameState.state.get("player_position", [0.0, 0.3, 4.2])
        if p is Array and p.size() == 3:
            player.global_position = Vector3(float(p[0]), float(p[1]), float(p[2]))
        _sync_guitar_state()
        if not GameState.inventory.changed.is_connected(_refresh_inventory):
            GameState.inventory.changed.connect(_refresh_inventory)
        _refresh_inventory()

func _toggle_admin() -> void:
    _admin_box.visible = not _admin_box.visible

func _unlock_admin() -> void:
    if _admin_in.text == GameState.ADMIN_CODE:
        GameState.admin_enabled = true
        _admin_tools.visible = true
        GameState.notify("Админ-панель открыта", 2.0)

func _add_5000() -> void:
    GameState.add_money(5000)

func _on_toast(m: String, d: float) -> void:
    _toast_lbl.text = m
    _toast_t = d

func _on_prompt(t: String) -> void:
    _prompt_lbl.text = t

func _build_hud() -> void:
    var hud := CanvasLayer.new()
    add_child(hud)
    _dialog_box = PanelContainer.new()
    _dialog_box.visible = false
    _dialog_box.position = Vector2(280, 180)
    _dialog_box.custom_minimum_size = Vector2(720, 230)
    var dialog_col := VBoxContainer.new()
    _dialog_name = Label.new()
    _dialog_name.add_theme_font_size_override("font_size", 24)
    dialog_col.add_child(_dialog_name)
    _dialog_text = Label.new()
    _dialog_text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
    _dialog_text.custom_minimum_size = Vector2(680, 120)
    dialog_col.add_child(_dialog_text)
    _add_btn(dialog_col, "Продолжить", _close_dialog)
    _dialog_box.add_child(dialog_col)
    hud.add_child(_dialog_box)

    _kiosk_panel = PanelContainer.new()
    _kiosk_panel.visible = false
    _kiosk_panel.position = Vector2(130, 70)
    _kiosk_panel.custom_minimum_size = Vector2(1020, 580)
    var kiosk_col := VBoxContainer.new()
    var kiosk_title := Label.new()
    kiosk_title.text = "СОЮЗПЕЧАТЬ · Склад и торговля"
    kiosk_title.add_theme_font_size_override("font_size", 24)
    kiosk_col.add_child(kiosk_title)
    _kiosk_money_lbl = Label.new()
    kiosk_col.add_child(_kiosk_money_lbl)
    var kiosk_scroll := ScrollContainer.new()
    kiosk_scroll.custom_minimum_size = Vector2(980, 440)
    kiosk_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
    _kiosk_list = VBoxContainer.new()
    _kiosk_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
    kiosk_scroll.add_child(_kiosk_list)
    kiosk_col.add_child(kiosk_scroll)
    _add_btn(kiosk_col, "Закрыть", _close_kiosk)
    _kiosk_panel.add_child(kiosk_col)
    hud.add_child(_kiosk_panel)

    _intercom_panel = PanelContainer.new()
    _intercom_panel.visible = false
    _intercom_panel.position = Vector2(430, 230)
    _intercom_panel.custom_minimum_size = Vector2(420, 190)
    var intercom_col := VBoxContainer.new()
    var intercom_title := Label.new()
    intercom_title.text = "ДОМОФОН · ВВЕДИТЕ КОД"
    intercom_title.add_theme_font_size_override("font_size", 22)
    intercom_col.add_child(intercom_title)
    _intercom_input = LineEdit.new()
    _intercom_input.placeholder_text = "Код подъезда"
    _intercom_input.max_length = 8
    _intercom_input.text_submitted.connect(func(_value: String): _submit_intercom())
    intercom_col.add_child(_intercom_input)
    _add_btn(intercom_col, "Позвонить", _submit_intercom)
    _add_btn(intercom_col, "Отмена", func(): _intercom_panel.visible = false)
    _intercom_panel.add_child(intercom_col)
    hud.add_child(_intercom_panel)

    _inventory_panel = PanelContainer.new()
    _inventory_panel.visible = false
    _inventory_panel.position = Vector2(280, 100)
    _inventory_panel.custom_minimum_size = Vector2(720, 500)
    var inventory_col := VBoxContainer.new()
    var inventory_title := Label.new()
    inventory_title.text = "ИНВЕНТАРЬ"
    inventory_title.add_theme_font_size_override("font_size", 24)
    inventory_col.add_child(inventory_title)
    _inventory_hand_lbl = Label.new()
    inventory_col.add_child(_inventory_hand_lbl)
    var inventory_scroll := ScrollContainer.new()
    inventory_scroll.custom_minimum_size = Vector2(680, 350)
    inventory_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
    _inventory_list = VBoxContainer.new()
    _inventory_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
    inventory_scroll.add_child(_inventory_list)
    inventory_col.add_child(inventory_scroll)
    var inventory_buttons := HBoxContainer.new()
    _add_btn(inventory_buttons, "Убрать из рук", _clear_inventory_hand)
    _add_btn(inventory_buttons, "Закрыть", _close_inventory)
    inventory_col.add_child(inventory_buttons)
    _inventory_panel.add_child(inventory_col)
    hud.add_child(_inventory_panel)

    _top_lbl = Label.new()
    _top_lbl.position = Vector2(18, 14)
    hud.add_child(_top_lbl)
    _prompt_lbl = Label.new()
    _prompt_lbl.position = Vector2(440, 620)
    hud.add_child(_prompt_lbl)
    _guitar_hint_lbl = Label.new()
    _guitar_hint_lbl.text = "Можно играть на гитаре"
    _guitar_hint_lbl.position = Vector2(450, 90)
    _guitar_hint_lbl.visible = false
    hud.add_child(_guitar_hint_lbl)
    _toast_lbl = Label.new()
    _toast_lbl.position = Vector2(360, 56)
    hud.add_child(_toast_lbl)
    var row := HBoxContainer.new()
    row.position = Vector2(720, 14)
    hud.add_child(row)
    _add_btn(row, "Действие", _interact)
    _inventory_button = Button.new()
    _inventory_button.text = "Инвентарь"
    _inventory_button.pressed.connect(_open_inventory)
    row.add_child(_inventory_button)
    _add_btn(row, "Гитара", _toggle_guitar)
    _add_btn(row, "Бег", player.toggle_sprint)
    _add_btn(row, "Присесть", player.toggle_crouch)
    _add_btn(row, "Прыжок", player.jump)
    _add_btn(row, "Фонарик", _toggle_flashlight)
    _add_btn(row, "ТВ", _toggle_tv)
    _add_btn(row, "Радио", _toggle_radio)
    _add_btn(row, "Сохр", _do_save)
    _add_btn(row, "Загр", _do_load)
    _add_btn(row, "Админ", _toggle_admin)

    _admin_box = PanelContainer.new()
    _admin_box.visible = false
    _admin_box.position = Vector2(440, 180)
    var vb := VBoxContainer.new()
    _admin_in = LineEdit.new()
    _admin_in.placeholder_text = "Код (larek1992)"
    _admin_in.secret = true
    vb.add_child(_admin_in)
    _add_btn(vb, "Открыть админку", _unlock_admin)
    _admin_tools = VBoxContainer.new()
    _admin_tools.visible = false
    _add_btn(_admin_tools, "+5000 руб.", _add_5000)
    vb.add_child(_admin_tools)
    _admin_box.add_child(vb)
    hud.add_child(_admin_box)

    GameState.toast_requested.connect(_on_toast)
    GameState.inventory.changed.connect(_refresh_inventory)
    player.prompt_changed.connect(_on_prompt)

func _process(delta: float) -> void:
    _update_bus(delta)
    if _toast_t > 0.0:
        _toast_t -= delta
        if _toast_t <= 0.0:
            _toast_lbl.text = ""
    if _environment != null:
        _environment.fog_density = 0.004 + GameState.clock.fog * 0.018
    if _fridge_door_pivot != null:
        _fridge_door_pivot.rotation.y = -GameState.fridge.door_angle
    if _fridge_freezer_pivot != null:
        _fridge_freezer_pivot.rotation.y = -GameState.fridge.freezer_angle
    if _kiosk_lamp != null and player != null and player.camera != null:
        _kiosk_lamp.visible = player.camera.is_position_in_frustum(_kiosk_lamp.global_position)
    if _fridge_light != null:
        _fridge_light.visible = GameState.fridge.light_on
    if _apartment_door_pivot != null:
        _apartment_door_pivot.rotation.y = -1.35 if GameState.doors.apartment_door_open else 0.0
    if _entrance_door_pivot != null:
        _entrance_door_pivot.rotation.y = -1.35 if GameState.doors.entrance_door_open else 0.0
    if _roof_hatch_pivot != null:
        _roof_hatch_pivot.rotation.x = PI * 0.5 if GameState.rope.hatch_open else 0.0
        if _roof_hatch_actor != null:
            _roof_hatch_actor.prompt_text = "Закрыть люк крыши" if GameState.rope.hatch_open else "Открыть люк крыши"
    if _inventory_button != null:
        _inventory_button.visible = not GameState.is_playing_guitar
    if _guitar_hint_lbl != null:
        _guitar_hint_lbl.visible = GameState.is_playing_guitar and GameState.guitar_hint_timer > 0.0
    _top_lbl.text = "1992 | %s | %s | %d руб. | В руках: %s" % [GameState.format_clock(), GameState.clock.weather_name, int(GameState.state["money"]), _item_title(GameState.inventory.hand) if not GameState.inventory.hand.is_empty() else "пусто"]

func _input(event: InputEvent) -> void:
    if event is InputEventKey and event.pressed and not event.echo and event.keycode == KEY_E:
        _interact()
    elif event is InputEventScreenTouch:
        var ev := event as InputEventScreenTouch
        var hw := get_viewport().get_visible_rect().size.x * 0.5
        if ev.pressed:
            if ev.position.x < hw and _joy_id == -1:
                _joy_id = ev.index
                _joy_orig = ev.position
            elif ev.position.x >= hw and _look_id == -1:
                _look_id = ev.index
        else:
            if ev.index == _joy_id:
                _joy_id = -1
                player.touch_move = Vector2.ZERO
            elif ev.index == _look_id:
                _look_id = -1
    elif event is InputEventScreenDrag:
        var dev := event as InputEventScreenDrag
        if dev.index == _joy_id:
            player.touch_move = ((dev.position - _joy_orig) / 80.0).limit_length(1.0)
        elif dev.index == _look_id:
            player.apply_look(dev.relative * 0.0045)
''')


w("scripts/core/goods.gd", '''
extends RefCounted
const ALL := {
	"gum": {"name": "Жвачка «Турбина»", "base_price": 12, "from_day": 1, "cold": false, "imported": false},
	"paper": {"name": "Газета «Правда» / «Известия»", "base_price": 3, "from_day": 1, "cold": false, "imported": false},
	"soda": {"name": "Лимонад «Буратинка»", "base_price": 8, "from_day": 1, "cold": true, "imported": false},
	"choc": {"name": "Батончик «Сникерсон»", "base_price": 45, "from_day": 1, "cold": false, "imported": false},
	"cig": {"name": "Сигареты «Космонавт»", "base_price": 14, "from_day": 1, "cold": false, "imported": false},
	"beer": {"name": "Пиво «Заводское»", "base_price": 16, "from_day": 1, "cold": true, "imported": false},
	"batt": {"name": "Батарейки «Энерджи»", "base_price": 28, "from_day": 1, "cold": false, "imported": false},
	"vodka": {"name": "Спирт «Король»", "base_price": 190, "from_day": 1, "cold": false, "imported": false},
	"tape": {"name": "Кассета «Хиты-92»", "base_price": 130, "from_day": 1, "cold": false, "imported": false},
	"toy": {"name": "Электронная игра «Тетрис»", "base_price": 900, "from_day": 13, "cold": false, "imported": false},
	"tushonka": {"name": "Тушёнка «Говядина»", "base_price": 42, "from_day": 1, "cold": false, "imported": false},
	"kilka": {"name": "Килька в томате", "base_price": 9, "from_day": 1, "cold": false, "imported": false},
	"bread": {"name": "Хлеб «Дарницкий»", "base_price": 4, "from_day": 1, "cold": false, "imported": false},
	"mag": {"name": "Журнал «Mode International»", "base_price": 140, "from_day": 1, "cold": false, "imported": true},
	"mag2": {"name": "Журнал «Auto Welt»", "base_price": 160, "from_day": 1, "cold": false, "imported": true}
}

static func exists(id: String) -> bool:
	return ALL.has(id)

static func get_good(id: String) -> Dictionary:
	return ALL.get(id, {})
''')

w("scripts/core/inventory.gd", '''
extends RefCounted
signal changed

const ALIASES := {
	"aptkey": "key_apartment", "apartmentkey": "key_apartment",
	"entrance_key": "key_entrance", "intercom_key": "key_entrance",
	"cash": "money", "rubles": "money", "cigarettes": "cig",
	"cigarette": "cig", "weapon": "gun", "gun_item": "gun",
	"telephone": "phone", "torch": "flashlight", "book": "books",
	"chair_item": "chair", "desk_lamp": "lamp", "tv_rubin": "tv",
	"alarm_vityaz": "alarm"
}
var counts: Dictionary = {}
var hand: String = ""

static func canonical(id: String) -> String:
	var key := id.strip_edges()
	return str(ALIASES.get(key, key))

func count(id: String) -> int:
	return int(counts.get(canonical(id), 0))

func has_item(id: String, quantity: int = 1) -> bool:
	return quantity >= 0 and count(id) >= quantity

func add(id: String, quantity: int = 1) -> bool:
	var key := canonical(id)
	if key.is_empty() or quantity <= 0:
		return false
	counts[key] = count(key) + quantity
	changed.emit()
	return true

func remove(id: String, quantity: int = 1) -> bool:
	var key := canonical(id)
	if key.is_empty() or quantity <= 0 or count(key) < quantity:
		return false
	var left := count(key) - quantity
	if left == 0:
		counts.erase(key)
		if hand == key:
			hand = ""
	else:
		counts[key] = left
	changed.emit()
	return true

func equip(id: String) -> bool:
	var key := canonical(id)
	if key.is_empty():
		return false
	hand = key
	changed.emit()
	return true

func try_equip(id: String) -> bool:
	if not has_item(id):
		return false
	return equip(id)

func set_count(id: String, quantity: int) -> bool:
	var key := canonical(id)
	if key.is_empty() or quantity < 0:
		return false
	if quantity == 0:
		counts.erase(key)
		if hand == key:
			hand = ""
	else:
		counts[key] = quantity
	changed.emit()
	return true

func count_all() -> int:
	var total := 0
	for key in counts:
		total += int(counts[key])
	return total

func clear_hand() -> void:
	if not hand.is_empty():
		hand = ""
		changed.emit()

func capture() -> Dictionary:
	return {"counts": counts.duplicate(true), "hand": hand}

func restore(data: Dictionary) -> bool:
	var raw: Variant = data.get("counts", {})
	if not raw is Dictionary:
		return false
	var next: Dictionary = {}
	for id in raw:
		var quantity := int(raw[id])
		if str(id).is_empty() or quantity < 0:
			return false
		if quantity > 0:
			next[canonical(str(id))] = quantity
	var next_hand := canonical(str(data.get("hand", "")))
	counts = next
	hand = next_hand
	changed.emit()
	return true
''')

w("scripts/core/kiosk_economy.gd", '''
extends RefCounted
const Goods = preload("res://scripts/core/goods.gd")

var day: int = 1
var money: int = 5000
var dollars: int = 0
var debt: int = 2500
var exchange_rate: int = 110
var price_index: float = 1.0
var markup: float = 0.4
var prices: Dictionary = {}
var station_prices: Dictionary = {}
var stock: Dictionary = {}

func new_game(seed: int = -1) -> void:
	day = 1
	money = 5000
	dollars = 0
	debt = 2500
	exchange_rate = 110
	price_index = 1.0
	markup = 0.4
	stock.clear()
	prices.clear()
	station_prices.clear()
	var rng := RandomNumberGenerator.new()
	if seed < 0:
		rng.randomize()
	else:
		rng.seed = seed
	for id in Goods.ALL:
		var good: Dictionary = Goods.ALL[id]
		var price := maxi(1, roundi(float(good.base_price) * price_index * rng.randf_range(0.85, 1.2)))
		prices[id] = price
		var station_factor := rng.randf_range(0.65, 0.8) if id in ["cig", "vodka", "beer", "tape"] else rng.randf_range(1.0, 1.1)
		station_prices[id] = maxi(1, roundi(float(price) * station_factor))
	add_stock("gum", 6, float(prices["gum"]))
	add_stock("soda", 5, float(prices["soda"]))
	add_stock("paper", 5, float(prices["paper"]))
	add_stock("cig", 5, float(prices["cig"]))

func wholesale_price(id: String, station: bool = false) -> int:
	if not Goods.exists(id):
		return -1
	return int((station_prices if station else prices).get(id, -1))

func retail_price(id: String) -> int:
	var wholesale := wholesale_price(id)
	return -1 if wholesale < 0 else maxi(1, roundi(float(wholesale) * (1.0 + markup)))

func quantity(id: String) -> int:
	return int(stock.get(id, {}).get("quantity", 0))

func average_cost(id: String) -> float:
	return float(stock.get(id, {}).get("average_cost", 0.0))

func add_stock(id: String, quantity_to_add: int, unit_cost: float) -> bool:
	if not Goods.exists(id) or quantity_to_add <= 0 or not is_finite(unit_cost) or unit_cost < 0.0:
		return false
	var entry: Dictionary = stock.get(id, {"quantity": 0, "average_cost": 0.0})
	var old_qty := int(entry.quantity)
	var total := old_qty + quantity_to_add
	entry.average_cost = (float(entry.average_cost) * old_qty + unit_cost * quantity_to_add) / total
	entry.quantity = total
	stock[id] = entry
	return true

func take_stock(id: String, quantity_to_take: int) -> float:
	if not Goods.exists(id) or quantity_to_take < 0:
		return -1.0
	var entry: Dictionary = stock.get(id, {"quantity": 0, "average_cost": 0.0})
	var taken: int = mini(quantity_to_take, int(entry.quantity))
	entry.quantity = int(entry.quantity) - taken
	stock[id] = entry
	return float(taken) * float(entry.average_cost)

func earn(amount: int) -> bool:
	if amount < 0 or money > 2147483647 - amount:
		return false
	money += amount
	return true

func spend(amount: int) -> bool:
	if amount < 0 or money < amount:
		return false
	money -= amount
	return true

func sell_to_customer(id: String, quantity_to_sell: int) -> Dictionary:
	if not Goods.exists(id):
		return {"ok": false, "reason": "unknown_good"}
	if quantity_to_sell <= 0:
		return {"ok": false, "reason": "invalid_quantity"}
	if quantity(id) < quantity_to_sell:
		return {"ok": false, "reason": "not_enough_stock"}
	var payout := retail_price(id) * quantity_to_sell
	take_stock(id, quantity_to_sell)
	earn(payout)
	return {"ok": true, "amount": payout}

func restock(id: String, quantity_to_buy: int, station: bool = false) -> Dictionary:
	if not Goods.exists(id):
		return {"ok": false, "reason": "unknown_good"}
	if quantity_to_buy <= 0:
		return {"ok": false, "reason": "invalid_quantity"}
	var cost := wholesale_price(id, station) * quantity_to_buy
	if not spend(cost):
		return {"ok": false, "reason": "not_enough_money"}
	add_stock(id, quantity_to_buy, float(wholesale_price(id, station)))
	return {"ok": true, "amount": cost}

func advance_day() -> void:
	day += 1

func capture() -> Dictionary:
	return {
		"day": day, "money": money, "dollars": dollars, "debt": debt,
		"exchange_rate": exchange_rate, "price_index": price_index, "markup": markup,
		"prices": prices.duplicate(true), "station_prices": station_prices.duplicate(true),
		"stock": stock.duplicate(true)
	}

func restore(data: Dictionary) -> bool:
	var next_day := int(data.get("day", 0))
	var next_money := int(data.get("money", -1))
	var next_prices: Variant = data.get("prices", null)
	var next_station: Variant = data.get("station_prices", null)
	var next_stock: Variant = data.get("stock", null)
	if next_day < 1 or next_money < 0 or not next_prices is Dictionary or not next_station is Dictionary or not next_stock is Dictionary:
		return false
	for id in Goods.ALL:
		if not next_prices.has(id) or not next_station.has(id) or int(next_prices[id]) < 1 or int(next_station[id]) < 1:
			return false
	for id in next_stock:
		if not Goods.exists(str(id)) or not next_stock[id] is Dictionary:
			return false
		if int(next_stock[id].get("quantity", -1)) < 0:
			return false
		var cost := float(next_stock[id].get("average_cost", -1.0))
		if not is_finite(cost) or cost < 0.0:
			return false
	day = next_day
	money = next_money
	dollars = maxi(0, int(data.get("dollars", 0)))
	debt = maxi(0, int(data.get("debt", 0)))
	exchange_rate = maxi(1, int(data.get("exchange_rate", 110)))
	price_index = maxf(0.01, float(data.get("price_index", 1.0)))
	markup = maxf(0.0, float(data.get("markup", 0.4)))
	prices = next_prices.duplicate(true)
	station_prices = next_station.duplicate(true)
	stock = next_stock.duplicate(true)
	return true
''')

w("scripts/core/door_rules.gd", '''
extends RefCounted
signal state_changed
const INTERCOM_CODE := "1992"
const INTERCOM_RELEASE_SECONDS := 6.0

var entrance_release_timer: float = 0.0
var exit_button_pressed: bool = false
var entrance_door_open: bool = false
var apartment_door_open: bool = false
var apartment_door_locked: bool = true

func tick(delta: float) -> void:
	entrance_release_timer = maxf(0.0, entrance_release_timer - maxf(0.0, delta))
	if entrance_release_timer <= 0.0:
		exit_button_pressed = false

func submit_intercom(code: String) -> bool:
	if code.strip_edges() != INTERCOM_CODE:
		return false
	entrance_release_timer = INTERCOM_RELEASE_SECONDS
	state_changed.emit()
	return true

func press_exit_button() -> void:
	exit_button_pressed = true
	entrance_release_timer = INTERCOM_RELEASE_SECONDS
	state_changed.emit()

func try_open_entrance(from_inside: bool) -> bool:
	var permitted := exit_button_pressed if from_inside else entrance_release_timer > 0.0
	if not permitted:
		return false
	entrance_door_open = true
	state_changed.emit()
	return true

func close_entrance() -> void:
	entrance_door_open = false
	exit_button_pressed = false
	state_changed.emit()

func close_apartment_door(from_outside: bool) -> void:
	apartment_door_open = false
	if from_outside:
		apartment_door_locked = true
	state_changed.emit()

func try_open_apartment(key_in_hand: bool) -> bool:
	if apartment_door_locked and not key_in_hand:
		return false
	apartment_door_locked = false
	apartment_door_open = true
	state_changed.emit()
	return true

func capture() -> Dictionary:
	return {
		"entrance_release_timer": entrance_release_timer,
		"exit_button_pressed": exit_button_pressed,
		"entrance_door_open": entrance_door_open,
		"apartment_door_open": apartment_door_open,
		"apartment_door_locked": apartment_door_locked
	}

func restore(data: Dictionary) -> bool:
	var timer := float(data.get("entrance_release_timer", -1.0))
	if not is_finite(timer) or timer < 0.0 or timer > INTERCOM_RELEASE_SECONDS:
		return false
	entrance_release_timer = timer
	exit_button_pressed = bool(data.get("exit_button_pressed", false))
	entrance_door_open = bool(data.get("entrance_door_open", false))
	apartment_door_open = bool(data.get("apartment_door_open", false))
	apartment_door_locked = bool(data.get("apartment_door_locked", true))
	return true
''')

w("scripts/core/rope_system.gd", '''
extends RefCounted

enum ClimbState { DETACHED, READY, CLIMBING, AT_TOP, AT_BOTTOM }
const LADDER_CLIMB_SPEED: float = 0.62

var length: float = 1.46
var slack: float = 0.25
var height: float = 0.0
var min_height: float = 0.0
var max_height: float = 1.46
var joystick: float = 0.0
var state: int = ClimbState.DETACHED
var hatch_open: bool = false

var is_attached: bool:
    get: return state != ClimbState.DETACHED
var is_climbing: bool:
    get: return state == ClimbState.CLIMBING
var at_top: bool:
    get: return state == ClimbState.AT_TOP
var at_bottom: bool:
    get: return state == ClimbState.AT_BOTTOM
var climb_direction: int:
    get: return 1 if joystick > 0.0 else -1 if joystick < 0.0 else 0
var remaining_slack: float:
    get: return maxf(0.0, length - (height - min_height))

func _init(initial_length: float = 1.46) -> void:
    length = maxf(0.0, initial_length)
    max_height = length

func attach(bottom_height: float = 0.0, top_height: float = -1.0) -> bool:
    if not is_finite(bottom_height):
        return false
    var top := length if top_height < 0.0 else top_height
    if top <= bottom_height:
        return false
    min_height = bottom_height
    max_height = top
    height = bottom_height
    joystick = 0.0
    state = ClimbState.AT_BOTTOM
    return true

func attach_at_top(bottom_height: float = 0.0, top_height: float = -1.0) -> bool:
    if not attach(bottom_height, top_height):
        return false
    height = max_height
    joystick = 0.0
    state = ClimbState.AT_TOP
    return true

func detach() -> void:
    state = ClimbState.DETACHED
    joystick = 0.0
    height = min_height

func set_joystick(vertical: float) -> void:
    if not is_finite(vertical):
        return
    joystick = clampf(vertical, -1.0, 1.0)
    if not is_attached:
        return
    if absf(joystick) < 0.2:
        joystick = 0.0
        if state == ClimbState.CLIMBING:
            state = ClimbState.READY
        return
    state = ClimbState.CLIMBING

func set_original_ladder_input(move_y: float) -> void:
    set_joystick(-move_y)

func tick(seconds: float) -> void:
    if not is_finite(seconds) or seconds < 0.0:
        return
    if not is_attached or joystick == 0.0:
        return
    height = clampf(height + joystick * LADDER_CLIMB_SPEED * seconds, min_height, max_height)
    if height >= max_height - 0.000001:
        height = max_height
        state = ClimbState.AT_TOP
        joystick = 0.0
    elif height <= min_height + 0.000001:
        height = min_height
        state = ClimbState.AT_BOTTOM
        joystick = 0.0
    else:
        state = ClimbState.CLIMBING

func climb_up(seconds: float) -> bool:
    if not is_attached:
        return false
    set_joystick(1.0)
    tick(seconds)
    set_joystick(0.0)
    return at_top

func climb_down(seconds: float) -> bool:
    if not is_attached:
        return false
    set_joystick(-1.0)
    tick(seconds)
    set_joystick(0.0)
    return at_bottom

func toggle_hatch() -> bool:
    hatch_open = not hatch_open
    return hatch_open

func capture() -> Dictionary:
    return {"length":length,"slack":slack,"height":height,"min_height":min_height,"max_height":max_height,"joystick":joystick,"state":state,"hatch_open":hatch_open}

func restore(data: Dictionary) -> bool:
    var next_length := float(data.get("length",1.46))
    var next_min := float(data.get("min_height",0.0))
    var next_max := float(data.get("max_height",next_length))
    var next_height := float(data.get("height",0.0))
    var next_state := int(data.get("state",ClimbState.DETACHED))
    if not is_finite(next_length) or not is_finite(next_min) or not is_finite(next_max) or not is_finite(next_height):
        return false
    if next_length < 0.0 or next_max <= next_min or next_height < next_min or next_height > next_max:
        return false
    if next_state < ClimbState.DETACHED or next_state > ClimbState.AT_BOTTOM:
        return false
    length = next_length
    slack = maxf(0.0,float(data.get("slack",0.25)))
    min_height = next_min
    max_height = next_max
    height = next_height
    joystick = clampf(float(data.get("joystick",0.0)),-1.0,1.0)
    state = next_state
    hatch_open = bool(data.get("hatch_open",false))
    return true
''')

w("scripts/core/day_cycle.gd", '''
extends RefCounted
signal day_changed(day: int)
signal time_changed(hour: int, minute: int)
signal weather_changed(state: String)

const WEATHER_NAMES := ["ясно", "пасмурно", "морось", "дождь", "небольшой снег", "снег", "буран"]
const WEATHER_STATES := ["clear", "overcast", "drizzle", "rain", "light", "normal", "blizzard"]

var year: int = 1992
var month: int = 11
var day: int = 14
var game_day: int = 1
var hour: int = 8
var minute: int = 15
var game_minutes_per_real_second: float = 1.0
var weather: String = "normal"
var weather_name: String = "снег"
var snow: float = 0.65
var wind: float = 0.3
var fog: float = 0.0
var rain: float = 0.0
var _minute_accumulator: float = 0.0
var _weather_seed: int = 1992

var is_night: bool:
	get:
		return hour < 7 or hour >= 21

func update(delta: float) -> void:
	if delta <= 0.0:
		return
	_minute_accumulator += delta * game_minutes_per_real_second
	var minutes_to_advance := int(floor(_minute_accumulator))
	if minutes_to_advance <= 0:
		return
	_minute_accumulator -= float(minutes_to_advance)
	for i in range(minutes_to_advance):
		_advance_one_minute()

func _advance_one_minute() -> void:
	minute += 1
	if minute >= 60:
		minute = 0
		hour += 1
		if hour >= 24:
			hour = 0
			day += 1
			if day > _days_in_month(month, year):
				day = 1
				month += 1
				if month > 12:
					month = 1
					year += 1
			game_day += 1
			_apply_weather(false)
			day_changed.emit(game_day)
	time_changed.emit(hour, minute)

static func _days_in_month(m: int, y: int) -> int:
	match m:
		4, 6, 9, 11: return 30
		2: return 29 if (y % 400 == 0 or (y % 4 == 0 and y % 100 != 0)) else 28
		_: return 31

func format_clock() -> String:
	return "%02d:%02d" % [hour, minute]

func set_weather(state: String) -> bool:
	var idx := WEATHER_STATES.find(state.strip_edges().to_lower())
	if idx < 0:
		idx = WEATHER_NAMES.find(state.strip_edges().to_lower())
	if idx < 0:
		return false
	_apply_weather_kind(idx, _hash01(day + 7919))
	return true

func _apply_weather(initial: bool) -> void:
	var value := _hash01(game_day)
	var kind := 5 if initial and game_day == 1 else 0
	if not (initial and game_day == 1):
		if value < 0.15: kind = 0
		elif value < 0.35: kind = 1
		elif value < 0.50: kind = 2
		elif value < 0.62: kind = 3
		elif value < 0.78: kind = 4
		elif value < 0.92: kind = 5
		else: kind = 6
	_apply_weather_kind(kind, value)

func _apply_weather_kind(kind: int, value: float) -> void:
	var jitter := absf(value - 0.5) * 0.4
	weather = WEATHER_STATES[kind]
	weather_name = WEATHER_NAMES[kind]
	snow = clampf((0.28 if kind == 4 else 0.65 if kind == 5 else 1.0 if kind == 6 else 0.0) + jitter * 0.2, 0.0, 1.0)
	wind = clampf((1.0 if kind == 6 else 0.55 if kind == 3 else 0.3) + jitter, 0.0, 1.0)
	fog = clampf((0.8 if kind == 6 else 0.35 if kind in [2, 3] else 0.15 if kind == 1 else 0.0) + jitter * 0.2, 0.0, 1.0)
	rain = clampf((1.0 if kind == 3 else 0.35 if kind == 2 else 0.0) + jitter * 0.1, 0.0, 1.0)
	weather_changed.emit(weather)

func _hash01(day_value: int) -> float:
	var x: int = int((day_value * 92837111) ^ (_weather_seed * 689287499)) & 0xffffffff
	x = (x ^ (x >> 16)) & 0xffffffff
	x = (x * 0x7feb352d) & 0xffffffff
	x = (x ^ (x >> 15)) & 0xffffffff
	x = (x * 0x846ca68b) & 0xffffffff
	x = (x ^ (x >> 16)) & 0xffffffff
	return float(x & 0xffffff) / 16777216.0

func capture() -> Dictionary:
	return {
		"year": year, "month": month, "day": day, "game_day": game_day, "hour": hour, "minute": minute,
		"remainder": _minute_accumulator, "weather": weather,
		"snow": snow, "wind": wind, "fog": fog, "rain": rain
	}

func restore(data: Dictionary) -> bool:
	var y := int(data.get("year", 0))
	var m := int(data.get("month", 0))
	var d := int(data.get("day", 0))
	var h := int(data.get("hour", -1))
	var n := int(data.get("minute", -1))
	if y < 1900 or m < 1 or m > 12 or d < 1 or d > _days_in_month(m, y) or h < 0 or h > 23 or n < 0 or n > 59:
		return false
	year = y
	month = m
	day = d
	game_day = maxi(1, int(data.get("game_day", 1)))
	hour = h
	minute = n
	_minute_accumulator = clampf(float(data.get("remainder", 0.0)), 0.0, 0.999999)
	_apply_weather(false)
	var saved_weather := str(data.get("weather", ""))
	if not saved_weather.is_empty():
		set_weather(saved_weather)
	snow = clampf(float(data.get("snow", snow)), 0.0, 1.0)
	wind = clampf(float(data.get("wind", wind)), 0.0, 1.0)
	fog = clampf(float(data.get("fog", fog)), 0.0, 1.0)
	rain = clampf(float(data.get("rain", rain)), 0.0, 1.0)
	return true
''')

w("scripts/core/fridge_system.gd", '''
extends RefCounted
const NORMAL_CHAMBER_TEMP := 4.5
const NORMAL_FREEZER_TEMP := -12.0
const PHOTO_SLOT_COUNT := 3

var door_open: bool = false
var door_angle: float = 0.0
var freezer_open: bool = false
var freezer_angle: float = 0.0
var drawer_open: bool = false
var drawer_position: float = 0.0
var thermostat: int = 4
var chamber_temp: float = NORMAL_CHAMBER_TEMP
var freezer_temp: float = NORMAL_FREEZER_TEMP
var frost_level: float = 0.6
var compressor_running: bool = true
var photos: Array[String] = ["", "", ""]

var light_on: bool:
    get:
        return door_angle > 0.15

func toggle_door() -> bool:
    door_open = not door_open
    return door_open

func toggle_freezer() -> bool:
    freezer_open = not freezer_open
    return freezer_open

func toggle_drawer() -> bool:
    drawer_open = not drawer_open
    return drawer_open

func set_thermostat(value: int) -> void:
    thermostat = clampi(value, 1, 7)

func place_photo(slot: int, photo_id: String) -> bool:
    if slot < 0 or slot >= PHOTO_SLOT_COUNT:
        return false
    photos[slot] = photo_id
    return true

func remove_photo(slot: int) -> bool:
    if slot < 0 or slot >= PHOTO_SLOT_COUNT:
        return false
    photos[slot] = ""
    return true

func update(delta: float) -> void:
    if not is_finite(delta) or delta <= 0.0:
        return
    var door_target := 1.55 if door_open else 0.0
    var freezer_target := 1.25 if freezer_open else 0.0
    var drawer_target := 0.22 if drawer_open else 0.0
    door_angle = move_toward(door_angle, door_target, delta * 6.5)
    freezer_angle = move_toward(freezer_angle, freezer_target, delta * 6.5)
    drawer_position = move_toward(drawer_position, drawer_target, delta * 0.9)
    var chamber_target := 12.0 - float(thermostat) * 0.35 if door_angle > 0.15 else NORMAL_CHAMBER_TEMP - float(thermostat - 4) * 0.6
    var freezer_target_temp := -8.5 if freezer_angle > 0.15 else NORMAL_FREEZER_TEMP
    chamber_temp = lerpf(chamber_temp, chamber_target, clampf(delta * 0.12, 0.0, 1.0))
    freezer_temp = lerpf(freezer_temp, freezer_target_temp, clampf(delta * 0.08, 0.0, 1.0))
    compressor_running = chamber_temp > chamber_target + 0.15
    frost_level = clampf(frost_level + (delta * 0.01 if door_angle > 0.15 else -delta * 0.002), 0.0, 1.0)

func capture() -> Dictionary:
    return {
        "door_open": door_open, "door_angle": door_angle,
        "freezer_open": freezer_open, "freezer_angle": freezer_angle,
        "drawer_open": drawer_open, "drawer_position": drawer_position,
        "thermostat": thermostat, "chamber_temp": chamber_temp,
        "freezer_temp": freezer_temp, "frost_level": frost_level,
        "compressor_running": compressor_running, "photos": photos.duplicate()
    }

func restore(data: Dictionary) -> bool:
    var angle := float(data.get("door_angle", 0.0))
    var freezer_angle_value := float(data.get("freezer_angle", 0.0))
    var drawer_value := float(data.get("drawer_position", 0.0))
    var chamber := float(data.get("chamber_temp", NORMAL_CHAMBER_TEMP))
    var freezer := float(data.get("freezer_temp", NORMAL_FREEZER_TEMP))
    var frost := float(data.get("frost_level", 0.6))
    var photo_data: Variant = data.get("photos", ["", "", ""])
    if not is_finite(angle) or angle < 0.0 or angle > 1.55:
        return false
    if not is_finite(freezer_angle_value) or freezer_angle_value < 0.0 or freezer_angle_value > 1.25:
        return false
    if not is_finite(drawer_value) or drawer_value < 0.0 or drawer_value > 0.22:
        return false
    if not is_finite(chamber) or not is_finite(freezer) or not is_finite(frost) or frost < 0.0 or frost > 1.0:
        return false
    if not photo_data is Array or photo_data.size() != PHOTO_SLOT_COUNT:
        return false
    door_open = bool(data.get("door_open", false))
    door_angle = angle
    freezer_open = bool(data.get("freezer_open", false))
    freezer_angle = freezer_angle_value
    drawer_open = bool(data.get("drawer_open", false))
    drawer_position = drawer_value
    thermostat = clampi(int(data.get("thermostat", 4)), 1, 7)
    chamber_temp = chamber
    freezer_temp = freezer
    frost_level = frost
    compressor_running = bool(data.get("compressor_running", true))
    photos.clear()
    for photo in photo_data:
        photos.append(str(photo))
    return true
''')

w("tests/core_smoke_test.gd", '''
extends SceneTree
const Inventory = preload("res://scripts/core/inventory.gd")
const Economy = preload("res://scripts/core/kiosk_economy.gd")
const DoorRules = preload("res://scripts/core/door_rules.gd")
const DayCycle = preload("res://scripts/core/day_cycle.gd")
const Fridge = preload("res://scripts/core/fridge_system.gd")
const Rope = preload("res://scripts/core/rope_system.gd")
const NpcActor = preload("res://scripts/npc/npc_actor.gd")

func _expect(condition: bool, message: String) -> void:
	if not condition:
		push_error("CORE_SMOKE_TEST failed: " + message)
		quit(1)

func _initialize() -> void:
	var inventory = Inventory.new()
	assert(inventory.add("cigarettes", 3))
	assert(inventory.count("cig") == 3)
	assert(inventory.equip("cig"))
	assert(inventory.remove("cig", 3))
	assert(inventory.hand.is_empty())
	assert(not inventory.remove("cig", 1))
	var snapshot: Dictionary = {"counts": {"guitar": 2}, "hand": "guitar"}
	assert(inventory.restore(snapshot))
	assert(inventory.count("guitar") == 2)
	assert(inventory.equip("flashlight"))
	assert(not inventory.try_equip("flashlight"))
	assert(inventory.add("flashlight", 1))
	assert(inventory.try_equip("flashlight"))
	assert(inventory.count_all() == 3)

	var economy = Economy.new()
	economy.new_game(1992)
	assert(economy.money == 5000)
	assert(economy.quantity("gum") == 6)
	var before: int = economy.money
	var sold: Dictionary = economy.sell_to_customer("gum", 1)
	assert(sold.ok)
	assert(economy.quantity("gum") == 5)
	assert(economy.money > before)
	assert(not economy.sell_to_customer("missing", 1).ok)
	var economy_snapshot: Dictionary = economy.capture()
	var restored = Economy.new()
	assert(restored.restore(economy_snapshot))
	assert(restored.money == economy.money)
	assert(restored.quantity("gum") == 5)

	var doors = DoorRules.new()
	assert(not doors.try_open_entrance(false))
	assert(not doors.submit_intercom("0000"))
	assert(doors.submit_intercom("1992"))
	assert(doors.try_open_entrance(false))
	doors.close_entrance()
	doors.tick(6.0)
	assert(not doors.try_open_entrance(false))
	doors.press_exit_button()
	assert(doors.try_open_entrance(true))
	assert(not doors.try_open_apartment(false))
	assert(doors.try_open_apartment(true))
	doors.close_apartment_door(true)
	assert(not doors.try_open_apartment(false))

\tvar rope = Rope.new(1.46)
\tassert(rope.attach(0.0,1.46))
\trope.set_original_ladder_input(-1.0)
\trope.tick(1.0)
\tassert(rope.height > 0.6 and rope.height < 0.7)
\tassert(rope.is_climbing)
\tassert(rope.toggle_hatch())
\tvar rope_snapshot: Dictionary = rope.capture()
\tvar restored_rope = Rope.new(1.46)
\tassert(restored_rope.restore(rope_snapshot))
\tassert(restored_rope.hatch_open)
\trestored_rope.set_joystick(1.0)
\trestored_rope.tick(10.0)
\tassert(restored_rope.at_top)
\trestored_rope.detach()
\tassert(not restored_rope.is_attached)

\tvar clock = DayCycle.new()
	assert(clock.restore({"year": 1992, "month": 2, "day": 28, "hour": 23, "minute": 59}))
	clock.update(1.0)
	assert(clock.year == 1992 and clock.month == 2 and clock.day == 29)
	assert(clock.game_day == 2)
	assert(clock.hour == 0 and clock.minute == 0)
	assert(clock.weather in DayCycle.WEATHER_STATES)
	var weather_snapshot: Dictionary = clock.capture()
	var restored_clock = DayCycle.new()
	assert(restored_clock.restore(weather_snapshot))
	assert(restored_clock.weather == clock.weather)
	assert(restored_clock.snow >= 0.0 and restored_clock.snow <= 1.0)
	assert(restored_clock.set_weather("blizzard"))
	assert(restored_clock.weather == "blizzard")

	var fridge = Fridge.new()
	assert(fridge.door_angle == 0.0)
	assert(fridge.toggle_door())
	fridge.update(1.0)
	assert(fridge.door_angle > 1.0)
	assert(fridge.light_on)
	fridge.set_thermostat(7)
	assert(fridge.thermostat == 7)
	var fridge_snapshot: Dictionary = fridge.capture()
	var restored_fridge = Fridge.new()
	assert(restored_fridge.restore(fridge_snapshot))
	assert(restored_fridge.thermostat == 7)
	assert(restored_fridge.door_open)

	var npc = NpcActor.new()
	npc.configure("marat", "Марат", "dialog_marat", "npc_x_marat.glb")
	_expect(npc.get_prompt() == "Поговорить: Марат", "NPC prompt")
	_expect(npc._dialogue_line().contains("ларька дяди Толи"), "NPC dialogue")
	_expect(not npc.apply_hit(Vector3(7.9, 0.0, 0.0)), "weak hit threshold")
	_expect(npc.apply_hit(Vector3(8.0, 0.0, 0.0)), "strong hit threshold")
	_expect(npc.ragdolled, "ragdoll state")
	_expect(npc.get_prompt().is_empty(), "ragdoll interaction lock")
	npc.revive()
	_expect(not npc.ragdolled, "NPC revive")
	_expect(npc.get_prompt() == "Поговорить: Марат", "revived prompt")
	npc.free()
	print("CORE_SMOKE_TEST: PASS")
	quit(0)
''')

print("Godot 4.3 project assembled successfully!")
