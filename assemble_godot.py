import os, shutil

root = "project"
for d in [
    "assets/models", "assets/textures", "assets/audio", "assets/video",
    "assets/icons", "assets/fonts", "data", "scenes", "shaders", "build",
    "scripts/autoload", "scripts/player", "scripts/world/appliances",
    "scripts/npc", "scripts/ui"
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
\t\tif inst != null and parent != null:
\t\t\tparent.add_child(inst)
\t\treturn inst
\treturn null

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
var admin_enabled: bool = false
var is_playing_guitar: bool = false
var guitar_hint_timer: float = 0.0
var state: Dictionary = {
\t"build": 248, "year": 1992, "month": 11, "day": 14, "hour": 8.25,
\t"money": 1500, "hunger": 82.0, "thirst": 80.0, "energy": 88.0,
\t"seller": false, "apt_door_locked": true, "has_apt_key": true,
\t"held_item": "", "tv_on": false, "tv_channel": 1, "radio_on": false,
\t"kiosk_stock": {"bread": 6, "sausage": 4, "vodka": 3, "beer": 6, "cig": 8, "stew": 4},
\t"prices": {"bread": 25, "sausage": 180, "vodka": 320, "beer": 65, "cig": 45, "stew": 140}
}

func _process(delta: float) -> void:
\tif guitar_hint_timer > 0.0:
\t\tguitar_hint_timer = maxf(0.0, guitar_hint_timer - delta)
\tstate["hour"] = fmod(float(state["hour"]) + delta / 60.0, 24.0)

func notify(msg: String, dur: float = 3.0) -> void:
\ttoast_requested.emit(msg, dur)

func add_money(v: int) -> void:
\tstate["money"] = maxi(0, int(state["money"]) + v)
\tstate_changed.emit()

func format_clock() -> String:
\tvar h := int(floor(float(state["hour"]))) % 24
\tvar m := int(floor((float(state["hour"]) - floor(float(state["hour"]))) * 60.0)) % 60
\treturn "%02d:%02d" % [h, m]

func save_game() -> void:
\tstate["seller"] = false
\tvar f := FileAccess.open(SAVE_PATH, FileAccess.WRITE)
\tif f != null:
\t\tf.store_string(JSON.stringify(state))
\t\tf.close()
\t\tnotify("Сохранено (Build 248 · Godot 4.3)", 2.0)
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

func _ready() -> void:
\tvar col := CollisionShape3D.new()
\tvar cap := CapsuleShape3D.new()
\tcap.radius = 0.28
\tcap.height = 1.72
\tcol.shape = cap
\tcol.position = Vector3(0, 0.86, 0)
\tadd_child(col)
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
\tray.target_position = Vector3(0, 0, -2.4)
\tcamera.add_child(ray)
\tflashlight = SpotLight3D.new()
\tflashlight.visible = false
\tflashlight.spot_range = 18.0
\tcamera.add_child(flashlight)
\tglobal_position = Vector3(41.8, 2.7, 76.2)

func apply_look(d: Vector2) -> void:
\tyaw -= d.x
\tpitch = clampf(pitch - d.y, -1.4, 1.4)
\trotation.y = yaw
\thead.rotation.x = pitch

func _physics_process(delta: float) -> void:
\tif not is_on_floor():
\t\tvelocity.y -= 14.5 * delta
\tvar mv := touch_move
\tif Input.is_key_pressed(KEY_W): mv.y -= 1.0
\tif Input.is_key_pressed(KEY_S): mv.y += 1.0
\tif Input.is_key_pressed(KEY_A): mv.x -= 1.0
\tif Input.is_key_pressed(KEY_D): mv.x += 1.0
\tvar dir := (transform.basis * Vector3(mv.x, 0, mv.y)).normalized()
\tvelocity.x = dir.x * 3.8
\tvelocity.z = dir.z * 3.8
\tmove_and_slide()
\tif is_on_floor() and Vector2(velocity.x, velocity.z).length() > 0.5:
\t\t_step_acc += Vector2(velocity.x, velocity.z).length() * delta
\t\tif _step_acc > 1.7:
\t\t\t_step_acc = 0.0
\t\t\tAudioManager.play_3d("walk_snow.mp3", global_position, -6.0)
\t_target = null
\tif ray.is_colliding():
\t\tvar c := ray.get_collider() as Node
\t\tif c != null and c.has_method("get_prompt"):
\t\t\t_target = c
\t\t\tprompt_changed.emit(str(c.get_prompt()))
\t\t\treturn
\tprompt_changed.emit("")

func interact() -> void:
\tif _target != null and _target.has_method("on_interact"):
\t\t_target.on_interact(self)
''')

w("scripts/main.gd", '''
extends Node3D
var player: PlayerController
var _bus: Node3D
var _bus_t: float = 0.0
var _joy_id: int = -1
var _joy_orig: Vector2 = Vector2.ZERO
var _look_id: int = -1
var _top_lbl: Label
var _prompt_lbl: Label
var _toast_lbl: Label
var _toast_t: float = 0.0
var _admin_box: PanelContainer
var _admin_in: LineEdit
var _admin_tools: VBoxContainer

func _ready() -> void:
\t_build_env()
\t_build_world()
\tplayer = PlayerController.new()
\tadd_child(player)
\t_build_hud()
\tAudioManager.start_ambience()
\tGameState.notify("Ларёк 1992 · Build 248 (Godot 4.3 Android)", 4.0)

func _build_env() -> void:
\tvar sun := DirectionalLight3D.new()
\tsun.rotation_degrees = Vector3(-42, 28, 0)
\tsun.shadow_enabled = true
\tadd_child(sun)
\tvar we := WorldEnvironment.new()
\tvar env := Environment.new()
\tvar sky := Sky.new()
\tsky.sky_material = ProceduralSkyMaterial.new()
\tenv.background_mode = Environment.BG_SKY
\tenv.sky = sky
\tenv.fog_enabled = true
\tenv.fog_density = 0.004
\twe.environment = env
\tadd_child(we)

func _box(sz: Vector3, pos: Vector3, col: Color) -> StaticBody3D:
\tvar sb := StaticBody3D.new()
\tsb.position = pos
\tvar cs := CollisionShape3D.new()
\tvar bs := BoxShape3D.new()
\tbs.size = sz
\tcs.shape = bs
\tsb.add_child(cs)
\tvar mi := MeshInstance3D.new()
\tvar bm := BoxMesh.new()
\tbm.size = sz
\tmi.mesh = bm
\tmi.material_override = AssetRegistry.make_mat(col)
\tsb.add_child(mi)
\treturn sb

func _build_world() -> void:
\tadd_child(_box(Vector3(1000, 1, 720), Vector3(0, -0.5, 0), Color(0.76, 0.78, 0.81)))
\tadd_child(_box(Vector3(7.6, 0.2, 6.4), Vector3(42.8, 2.5, 77.2), Color(0.48, 0.36, 0.25)))
\tvar apt := AssetRegistry.instantiate_model("apartment.glb", self)
\tif apt != null:
\t\tapt.position = Vector3(42.8, 2.6, 77.2)
\tadd_child(_box(Vector3(0.68, 0.88, 0.62), Vector3(41.62, 3.04, 77.09), Color(0.94, 0.93, 0.89)))
\tadd_child(_box(Vector3(0.64, 1.52, 0.60), Vector3(43.35, 3.36, 77.08), Color(0.91, 0.90, 0.86)))
\tvar tv := AssetRegistry.instantiate_model("rubin.glb", self)
\tif tv != null:
\t\ttv.position = Vector3(44.6, 3.35, 75.1)
\tvar rad := AssetRegistry.instantiate_model("radio.glb", self)
\tif rad != null:
\t\trad.position = Vector3(40.8, 3.45, 75.0)
\tadd_child(_box(Vector3(3.4, 2.7, 2.6), Vector3(0, 1.35, 0), Color(0.24, 0.38, 0.48)))
\tvar kl := OmniLight3D.new()
\tkl.position = Vector3(0, 2.45, 1.6)
\tkl.light_color = Color(1.0, 0.90, 0.65)
\tkl.light_energy = 2.4
\tkl.omni_range = 12.0
\tadd_child(kl)
\tvar stop := AssetRegistry.instantiate_model("busstop.glb", self)
\tif stop != null:
\t\tstop.position = Vector3(8.0, 0.0, 3.55)
\t_bus = Node3D.new()
\tAssetRegistry.instantiate_model("paz652.glb", _bus)
\t_bus.position = Vector3(-20.0, 0.0, 8.4)
\tadd_child(_bus)
\tvar npc_models := ["npc_x_man_w1.glb", "npc_x_woman_w1.glb", "npc_x_gop_w1.glb", "npc_x_grandma_w1.glb", "npc_x_marat.glb", "npc_x_zina.glb"]
\tfor i in range(npc_models.size()):
\t\tvar n := AssetRegistry.instantiate_model(npc_models[i], self)
\t\tif n != null:
\t\t\tn.position = Vector3(-6.0 + float(i) * 3.5, 0.0, 5.2)

func _add_btn(parent: Node, label_txt: String, cb: Callable) -> void:
\tvar b := Button.new()
\tb.text = label_txt
\tb.pressed.connect(cb)
\tparent.add_child(b)

func _tp_apt() -> void:
\tplayer.global_position = Vector3(41.8, 2.7, 76.2)

func _tp_kiosk() -> void:
\tplayer.global_position = Vector3(0.0, 0.3, 4.2)

func _toggle_tv() -> void:
\tGameState.state["tv_on"] = not bool(GameState.state["tv_on"])
\tGameState.state["tv_channel"] = (int(GameState.state["tv_channel"]) % 10) + 1
\tAudioManager.set_tv(Vector3(44.6, 3.35, 75.1), bool(GameState.state["tv_on"]), int(GameState.state["tv_channel"]))
\tGameState.notify("ТВ Рубин: канал %d" % int(GameState.state["tv_channel"]), 2.0)

func _toggle_radio() -> void:
\tGameState.state["radio_on"] = not bool(GameState.state["radio_on"])
\tAudioManager.set_radio(Vector3(40.8, 3.45, 75.0), bool(GameState.state["radio_on"]))

func _do_save() -> void:
\tGameState.save_game()

func _toggle_admin() -> void:
\t_admin_box.visible = not _admin_box.visible

func _unlock_admin() -> void:
\tif _admin_in.text == GameState.ADMIN_CODE:
\t\tGameState.admin_enabled = true
\t\t_admin_tools.visible = true
\t\tGameState.notify("Админ-панель открыта", 2.0)

func _add_5000() -> void:
\tGameState.add_money(5000)

func _on_toast(m: String, d: float) -> void:
\t_toast_lbl.text = m
\t_toast_t = d

func _on_prompt(t: String) -> void:
\t_prompt_lbl.text = t

func _build_hud() -> void:
\tvar hud := CanvasLayer.new()
\tadd_child(hud)
\t_top_lbl = Label.new()
\t_top_lbl.position = Vector2(18, 14)
\thud.add_child(_top_lbl)
\t_prompt_lbl = Label.new()
\t_prompt_lbl.position = Vector2(440, 620)
\thud.add_child(_prompt_lbl)
\t_toast_lbl = Label.new()
\t_toast_lbl.position = Vector2(360, 56)
\thud.add_child(_toast_lbl)
\tvar row := HBoxContainer.new()
\trow.position = Vector2(720, 14)
\thud.add_child(row)
\t_add_btn(row, "Кв.4", _tp_apt)
\t_add_btn(row, "Ларёк", _tp_kiosk)
\t_add_btn(row, "ТВ", _toggle_tv)
\t_add_btn(row, "Радио", _toggle_radio)
\t_add_btn(row, "Сохр", _do_save)
\t_add_btn(row, "Админ", _toggle_admin)

\t_admin_box = PanelContainer.new()
\t_admin_box.visible = false
\t_admin_box.position = Vector2(440, 180)
\tvar vb := VBoxContainer.new()
\t_admin_in = LineEdit.new()
\t_admin_in.placeholder_text = "Код (larek1992)"
\t_admin_in.secret = true
\tvb.add_child(_admin_in)
\t_add_btn(vb, "Открыть админку", _unlock_admin)
\t_admin_tools = VBoxContainer.new()
\t_admin_tools.visible = false
\t_add_btn(_admin_tools, "+5000 руб.", _add_5000)
\tvb.add_child(_admin_tools)
\t_admin_box.add_child(vb)
\thud.add_child(_admin_box)

\tGameState.toast_requested.connect(_on_toast)
\tplayer.prompt_changed.connect(_on_prompt)

func _process(delta: float) -> void:
\t_bus_t += delta
\tif _bus != null:
\t\t_bus.position.x = -60.0 + fmod(_bus_t * 8.0, 160.0)
\tif _toast_t > 0.0:
\t\t_toast_t -= delta
\t\tif _toast_t <= 0.0:
\t\t\t_toast_lbl.text = ""
\t_top_lbl.text = "1992 | %s | %d руб. | Build 248 Godot 4.3" % [GameState.format_clock(), int(GameState.state["money"])]

func _input(event: InputEvent) -> void:
\tif event is InputEventScreenTouch:
\t\tvar ev := event as InputEventScreenTouch
\t\tvar hw := get_viewport().get_visible_rect().size.x * 0.5
\t\tif ev.pressed:
\t\t\tif ev.position.x < hw and _joy_id == -1:
\t\t\t\t_joy_id = ev.index
\t\t\t\t_joy_orig = ev.position
\t\t\telif ev.position.x >= hw and _look_id == -1:
\t\t\t\t_look_id = ev.index
\t\telse:
\t\t\tif ev.index == _joy_id:
\t\t\t\t_joy_id = -1
\t\t\t\tplayer.touch_move = Vector2.ZERO
\t\t\telif ev.index == _look_id:
\t\t\t\t_look_id = -1
\telif event is InputEventScreenDrag:
\t\tvar dev := event as InputEventScreenDrag
\t\tif dev.index == _joy_id:
\t\t\tplayer.touch_move = ((dev.position - _joy_orig) / 80.0).limit_length(1.0)
\t\telif dev.index == _look_id:
\t\t\tplayer.apply_look(dev.relative * 0.0045)
''')
print("Godot 4.3 project assembled successfully!")
