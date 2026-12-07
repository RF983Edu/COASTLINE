extends Node3D

# COASTLINE prototype: a procedural third-person coastal life-sim.
# Controls: WASD move, mouse look, Shift sprint, Space jump, E interact, Esc release mouse.

var player: CharacterBody3D
var pivot: Node3D
var camera: Camera3D
var outfit_index := 0
var outfits := [Color("#e9a3a0"), Color("#4f86a6"), Color("#d6b86b"), Color("#a58ac7"), Color("#e6e1d8")]
var outfit_names := ["Coral casual", "Coastal blue", "Sunny day", "Lavender", "Classic white"]
var money := 1250
var meals := 0
var energy := 100
var strength := 10
var friendship := 0
var in_vehicle := false
var status_label: Label
var stats_label: Label
var hint_label: Label
var vehicle: Node3D
var player_visual: Node3D
var body_mesh: MeshInstance3D
var shirt_mesh: MeshInstance3D
var hair_mesh: MeshInstance3D
var camera_yaw := 0.0
var camera_pitch := -0.16
var gravity := 18.0
var sun_light: DirectionalLight3D
var world_minutes := 8.0 * 60.0

func _ready() -> void:
    _setup_input()
    _build_world()
    _build_player()
    _build_ui()
    Input.mouse_mode = Input.MOUSE_MODE_CAPTURED

func _setup_input() -> void:
    # Key polling is used for movement; mouse events are handled below.
    pass

func _mat(color: Color, roughness := 0.88) -> StandardMaterial3D:
    var m := StandardMaterial3D.new()
    m.albedo_color = color
    m.roughness = roughness
    return m

func _add_box(parent: Node3D, size: Vector3, pos: Vector3, color: Color, node_name := "Prop") -> MeshInstance3D:
    var mesh := MeshInstance3D.new()
    var shape := BoxMesh.new()
    shape.size = size
    mesh.mesh = shape
    mesh.position = pos
    mesh.material_override = _mat(color)
    mesh.name = node_name
    parent.add_child(mesh)
    return mesh

func _build_world() -> void:
    var env_node := WorldEnvironment.new()
    var env := Environment.new()
    env.background_mode = Environment.BG_SKY
    var sky := Sky.new()
    var sky_mat := ProceduralSkyMaterial.new()
    sky_mat.sky_top_color = Color("#28618f")
    sky_mat.sky_horizon_color = Color("#b7d5df")
    sky_mat.ground_bottom_color = Color("#273b35")
    sky_mat.ground_horizon_color = Color("#8a9b8e")
    sky.sky_material = sky_mat
    env.sky = sky
    env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
    env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
    env_node.environment = env
    add_child(env_node)

    sun_light = DirectionalLight3D.new()
    sun_light.rotation_degrees = Vector3(-48, -28, 0)
    sun_light.light_energy = 1.25
    sun_light.shadow_enabled = true
    add_child(sun_light)

    var ground := _add_box(self, Vector3(260, 1, 260), Vector3(0, -0.55, 0), Color("#66804b"), "IslandGround")
    var beach := _add_box(self, Vector3(260, 0.35, 34), Vector3(0, -0.05, -58), Color("#d6c18f"), "SandyBeach")
    var sea := _add_box(self, Vector3(260, 0.3, 115), Vector3(0, -0.02, -132), Color("#167b91"), "ArabianSea")
    sea.material_override = _mat(Color("#167b91"), 0.24)

    _add_box(self, Vector3(11, 0.12, 240), Vector3(0, 0.03, 22), Color("#343638"), "CoastalRoad")
    for z in range(-90, 140, 13):
        _add_box(self, Vector3(0.18, 0.035, 5.2), Vector3(0, 0.12, float(z)), Color("#eee1b5"), "RoadMarking")

    # A small coastal neighbourhood around the road.
    var wall_colors = [Color("#e8d4b4"), Color("#d8e0d1"), Color("#d8a88b"), Color("#e5dfc9")]
    for side in [-1, 1]:
        for i in range(5):
            var x := float(side) * (14.0 + float(i % 2) * 5.0)
            var z := -2.0 + float(i) * 25.0
            var wall := wall_colors[i % wall_colors.size()]
            _add_box(self, Vector3(8, 4.2, 7), Vector3(x, 2.1, z), wall, "CoastalHome")
            _add_box(self, Vector3(9, 0.7, 8), Vector3(x, 4.45, z), Color("#854d36"), "TerracottaRoof")
            _add_box(self, Vector3(1.1, 2.2, 0.12), Vector3(x, 1.1, z - 3.56), Color("#543b2d"), "FrontDoor")
            _add_box(self, Vector3(1.1, 0.9, 0.12), Vector3(x - 2.2, 2.3, z - 3.57), Color("#426b78"), "Window")

    # Palm grove: trunks with simple fronds.
    for i in range(32):
        var side := -1.0 if i % 2 == 0 else 1.0
        var x := side * (25.0 + float(i % 4) * 6.0)
        var z := -45.0 + float(i) * 6.5
        _add_palm(Vector3(x, 0, z))

    # Player's home marker and a simple parked car.
    _add_box(self, Vector3(10, 0.25, 8), Vector3(-18, 0.2, 38), Color("#c9b18c"), "HomeVeranda")
    _add_box(self, Vector3(8, 3.8, 7), Vector3(-18, 2.1, 34), Color("#e6d7bd"), "PlayerHome")
    _add_box(self, Vector3(9, 0.65, 8), Vector3(-18, 4.25, 34), Color("#8c4938"), "PlayerHomeRoof")
    _build_vehicle(Vector3(6, 0.8, 30))
    _add_box(self, Vector3(5, 0.15, 2), Vector3(8, 0.12, 12), Color("#c8c0a6"), "BusStop")

func _add_palm(pos: Vector3) -> void:
    var trunk := MeshInstance3D.new()
    var trunk_mesh := CylinderMesh.new()
    trunk_mesh.top_radius = 0.13
    trunk_mesh.bottom_radius = 0.28
    trunk_mesh.height = 7.0
    trunk.mesh = trunk_mesh
    trunk.position = pos + Vector3(0, 3.5, 0)
    trunk.material_override = _mat(Color("#795333"))
    add_child(trunk)
    for i in range(7):
        var a := TAU * float(i) / 7.0
        var leaf := _add_box(self, Vector3(0.35, 0.12, 4.5), pos + Vector3(cos(a) * 1.5, 6.7, sin(a) * 1.5), Color("#28633a"), "PalmFrond")
        leaf.rotation.y = -a
        leaf.rotation.x = -0.25

func _build_vehicle(pos: Vector3) -> void:
    vehicle = Node3D.new()
    vehicle.position = pos
    add_child(vehicle)
    _add_box(vehicle, Vector3(3.6, 1.0, 5.8), Vector3.ZERO, Color("#b84b3d"), "CarBody")
    _add_box(vehicle, Vector3(2.8, 1.0, 2.8), Vector3(0, 0.85, -0.25), Color("#8ab4c1"), "CarWindows")
    for x in [-1.65, 1.65]:
        for z in [-1.8, 1.8]:
            var wheel := MeshInstance3D.new()
            var wm := CylinderMesh.new()
            wm.top_radius = 0.48
            wm.bottom_radius = 0.48
            wm.height = 0.28
            wheel.mesh = wm
            wheel.rotation_degrees.z = 90
            wheel.position = Vector3(x, -0.35, z)
            wheel.material_override = _mat(Color("#202326"))
            vehicle.add_child(wheel)

func _build_player() -> void:
    player = CharacterBody3D.new()
    player.name = "PlayerCharacter"
    player.position = Vector3(0, 0.1, 25)
    add_child(player)

    var collision := CollisionShape3D.new()
    var capsule := CapsuleShape3D.new()
    capsule.radius = 0.36
    capsule.height = 1.72
    collision.shape = capsule
    collision.position.y = 0.86
    player.add_child(collision)

    player_visual = Node3D.new()
    player.add_child(player_visual)
    body_mesh = _mesh_capsule(0.34, 1.25, Color("#d9a27f"), Vector3(0, 1.12, 0))
    player_visual.add_child(body_mesh)
    shirt_mesh = _mesh_capsule(0.39, 0.72, outfits[outfit_index], Vector3(0, 1.35, 0))
    player_visual.add_child(shirt_mesh)
    hair_mesh = _mesh_sphere(0.37, Color("#29201d"), Vector3(0, 1.98, 0))
    player_visual.add_child(hair_mesh)
    var face := _mesh_sphere(0.27, Color("#d9a27f"), Vector3(0, 1.94, -0.12))
    player_visual.add_child(face)
    var hair_back := _add_box(player_visual, Vector3(0.48, 0.68, 0.3), Vector3(0, 1.82, 0.18), Color("#29201d"), "Hair")
    var legs := _mesh_capsule(0.23, 0.72, Color("#354b64"), Vector3(0, 0.48, 0))
    player_visual.add_child(legs)

    pivot = Node3D.new()
    pivot.position.y = 1.55
    player.add_child(pivot)
    var arm := SpringArm3D.new()
    arm.spring_length = 5.0
    arm.margin = 0.2
    pivot.add_child(arm)
    camera = Camera3D.new()
    camera.position = Vector3(0, 0.15, 0)
    camera.fov = 72
    arm.add_child(camera)
    camera.current = true

func _mesh_capsule(radius: float, height: float, color: Color, pos: Vector3) -> MeshInstance3D:
    var n := MeshInstance3D.new()
    var m := CapsuleMesh.new()
    m.radius = radius
    m.height = height
    n.mesh = m
    n.position = pos
    n.material_override = _mat(color)
    return n

func _mesh_sphere(radius: float, color: Color, pos: Vector3) -> MeshInstance3D:
    var n := MeshInstance3D.new()
    var m := SphereMesh.new()
    m.radius = radius
    m.height = radius * 2.0
    n.mesh = m
    n.position = pos
    n.material_override = _mat(color)
    return n

func _build_ui() -> void:
    var layer := CanvasLayer.new()
    add_child(layer)
    var panel := PanelContainer.new()
    panel.position = Vector2(18, 18)
    panel.custom_minimum_size = Vector2(290, 150)
    layer.add_child(panel)
    var box := VBoxContainer.new()
    panel.add_child(box)
    var title := Label.new()
    title.text = "COASTLINE  |  DAKSHIN COAST"
    title.add_theme_font_size_override("font_size", 17)
    box.add_child(title)
    stats_label = Label.new()
    box.add_child(stats_label)
    status_label = Label.new()
    status_label.text = "Welcome! Explore your coastal neighbourhood."
    status_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
    box.add_child(status_label)

    var actions := VBoxContainer.new()
    actions.position = Vector2(1030, 18)
    actions.custom_minimum_size = Vector2(230, 0)
    layer.add_child(actions)
    _add_action_button(actions, "Change outfit", _change_outfit)
    _add_action_button(actions, "Eat a meal  (-₹80)", _eat_meal)
    _add_action_button(actions, "Order food  (-₹150)", _order_food)
    _add_action_button(actions, "Gym session", _gym)
    _add_action_button(actions, "Rest at home", _rest)
    _add_action_button(actions, "Arm wrestling", _arm_wrestling)
    _add_action_button(actions, "Make a friend", _make_friend)
    _add_action_button(actions, "Enter / exit car  [E]", _toggle_vehicle)
    hint_label = Label.new()
    hint_label.text = "WASD move • Mouse look • Shift sprint • Space jump • E car"
    hint_label.position = Vector2(18, 675)
    layer.add_child(hint_label)
    _refresh_stats()

func _add_action_button(parent: VBoxContainer, text_value: String, callback: Callable) -> void:
    var b := Button.new()
    b.text = text_value
    b.custom_minimum_size = Vector2(220, 38)
    b.pressed.connect(callback)
    parent.add_child(b)

func _refresh_stats() -> void:
    if stats_label:
        stats_label.text = "Time: %s\\nWallet: ₹%d   |   Meals: %d\\nEnergy: %d   |   Strength: %d\\nFriendships: %d   |   Outfit: %s" % [_get_clock_text(), money, meals, energy, strength, friendship, outfit_names[outfit_index]]

func _say(message: String) -> void:
    status_label.text = message
    _refresh_stats()

func _change_outfit() -> void:
    outfit_index = (outfit_index + 1) % outfits.size()
    shirt_mesh.material_override = _mat(outfits[outfit_index])
    _say("Outfit changed: " + outfit_names[outfit_index] + ".")

func _eat_meal() -> void:
    if money < 80:
        _say("Not enough money for this meal.")
        return
    money -= 80
    meals += 1
    energy = mini(100, energy + 12)
    _say("You enjoyed a local coastal meal. Energy restored!")

func _order_food() -> void:
    if money < 150:
        _say("Not enough money to place a delivery order.")
        return
    money -= 150
    meals += 1
    energy = mini(100, energy + 18)
    _say("Food delivery arrived at your home. Order complete!")

func _gym() -> void:
    if energy < 15:
        _say("You're tired. Rest first, then return to training.")
        return
    energy -= 15
    strength += 2
    _say("Gym session complete! Strength and fitness improved.")

func _rest() -> void:
    energy = 100
    _say("You relaxed at home. Energy fully restored.")

func _arm_wrestling() -> void:
    if energy < 10:
        _say("Rest a little before entering the arm-wrestling challenge.")
        return
    energy -= 10
    strength += 1
    money += 50
    _say("You won a friendly arm-wrestling challenge and earned ₹50!")

func _make_friend() -> void:
    friendship += 1
    _say("You met someone in town. A new friendship is growing!")

func _toggle_vehicle() -> void:
    if player.global_position.distance_to(vehicle.global_position) > 5.5 and not in_vehicle:
        _say("Move closer to the parked car to use it.")
        return
    in_vehicle = not in_vehicle
    if in_vehicle:
        player.visible = false
        player.set_physics_process(false)
        vehicle.scale = Vector3.ONE
        _say("You got into the car. Use WASD to drive; press E to get out.")
    else:
        player.global_position = vehicle.global_position + Vector3(3, 0, 0)
        player.visible = true
        player.set_physics_process(true)
        _say("You got out of the car.")

func _unhandled_input(event: InputEvent) -> void:
    if event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
        camera_yaw -= event.relative.x * 0.0025
        camera_pitch = clamp(camera_pitch - event.relative.y * 0.002, -0.75, 0.35)
        pivot.rotation = Vector3(camera_pitch, camera_yaw, 0)
    elif event is InputEventKey and event.pressed:
        if event.keycode == KEY_ESCAPE:
            Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
        elif event.keycode == KEY_E:
            _toggle_vehicle()
    elif event is InputEventMouseButton and event.pressed:
        Input.mouse_mode = Input.MOUSE_MODE_CAPTURED

func _get_clock_text() -> String:
    var whole_minutes := int(world_minutes)
    var hour := int(whole_minutes / 60) % 24
    var minute := whole_minutes % 60
    return "%02d:%02d" % [hour, minute]

func _process(delta: float) -> void:
    # The in-game clock runs faster than real time: 8 game minutes per second.
    world_minutes = fmod(world_minutes + delta * 8.0, 24.0 * 60.0)
    var day_progress := float(world_minutes) / float(24 * 60)
    var daylight := clamp(sin((day_progress - 0.25) * TAU) * 0.5 + 0.5, 0.08, 1.0)
    if sun_light:
        sun_light.light_energy = 0.12 + daylight * 1.18
        sun_light.rotation_degrees.x = -10.0 - daylight * 65.0
    if stats_label:
        _refresh_stats()

func _physics_process(delta: float) -> void:
    if in_vehicle:
        _drive_vehicle(delta)
        return
    if not player.is_on_floor():
        player.velocity.y -= gravity * delta
    if Input.is_key_pressed(KEY_SPACE) and player.is_on_floor():
        player.velocity.y = 6.0

    var move := Vector2.ZERO
    if Input.is_key_pressed(KEY_A): move.x -= 1
    if Input.is_key_pressed(KEY_D): move.x += 1
    if Input.is_key_pressed(KEY_W): move.y += 1
    if Input.is_key_pressed(KEY_S): move.y -= 1
    move = move.normalized()

    var forward := Vector3(-sin(camera_yaw), 0, -cos(camera_yaw))
    var right := Vector3(cos(camera_yaw), 0, -sin(camera_yaw))
    var direction := (right * move.x + forward * move.y).normalized()
    var speed := 8.0 if Input.is_key_pressed(KEY_SHIFT) else 5.0
    if direction.length() > 0.01:
        player.velocity.x = direction.x * speed
        player.velocity.z = direction.z * speed
        player_visual.rotation.y = lerp_angle(player_visual.rotation.y, atan2(direction.x, direction.z), delta * 9.0)
    else:
        player.velocity.x = move_toward(player.velocity.x, 0.0, 20.0 * delta)
        player.velocity.z = move_toward(player.velocity.z, 0.0, 20.0 * delta)
    player.move_and_slide()

func _drive_vehicle(delta: float) -> void:
    var direction := 0.0
    if Input.is_key_pressed(KEY_W): direction = -1.0
    if Input.is_key_pressed(KEY_S): direction = 1.0
    vehicle.translate(Vector3(0, 0, direction * 12.0 * delta))
    if Input.is_key_pressed(KEY_A): vehicle.rotate_y(1.4 * delta)
    if Input.is_key_pressed(KEY_D): vehicle.rotate_y(-1.4 * delta)
