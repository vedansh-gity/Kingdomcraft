import json
import streamlit as st

st.set_page_config(
    page_title="KingdomCraft",
    page_icon="👑",
    layout="wide",
    initial_sidebar_state="expanded",
)

# -------------------- STYLE --------------------
st.markdown("""
<style>
.stApp {
    background:
        radial-gradient(circle at top left, rgba(126, 83, 35, .20), transparent 34%),
        linear-gradient(135deg, #10131c 0%, #1b1d2c 55%, #292033 100%);
    color: #f5e6c8;
}
h1, h2, h3 { color: #f4c76b !important; }
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #171923, #282033);
    border-right: 1px solid #8c672f;
}
div.stButton > button, div.stDownloadButton > button {
    background: linear-gradient(135deg, #8c5b22, #bd8134);
    color: #fff7e6;
    border: 1px solid #e5b65c;
    border-radius: 10px;
    font-weight: 700;
    min-height: 42px;
}
div.stButton > button:hover, div.stDownloadButton > button:hover {
    background: linear-gradient(135deg, #bd8134, #d69a45);
    color: white;
    border-color: #ffe09a;
}
.resource-card, .game-card {
    background: rgba(37, 40, 58, .94);
    border: 1px solid #8f6c37;
    border-radius: 15px;
    padding: 16px;
    min-height: 118px;
}
.resource-card { text-align: center; }
.resource-number { color: #f4c76b; font-size: 27px; font-weight: 800; }
.resource-label { color: #d9c9a7; font-size: 12px; letter-spacing: 2px; }
.castle-banner {
    background: linear-gradient(120deg, rgba(41,43,64,.96), rgba(73,53,31,.96));
    border: 2px solid #d2a34d;
    border-radius: 20px;
    padding: 28px 18px;
    text-align: center;
}
.castle-emoji { font-size: 72px; line-height: 1.2; }
.muted { color: #c8b995; }
.small-note { color: #c8b995; font-size: 13px; }
hr { border-color: rgba(210,163,77,.35); }
</style>
""", unsafe_allow_html=True)

# -------------------- GAME DATA --------------------
DEFAULTS = {
    "gold": 500,
    "wood": 300,
    "stone": 200,
    "food": 150,
    "kingdom_level": 1,
    "buildings": {"Farm": 0, "House": 0, "Lumber Mill": 0, "Quarry": 0, "Barracks": 0},
    "soldiers": 0,
    "citizens": 5,
    "claimed_missions": [],
    "unlocked_regions": ["Greenfields"],
    "total_gold_collected": 0,
    "total_wood_collected": 0,
    "total_stone_collected": 0,
}
for key, value in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = value.copy() if isinstance(value, (dict, list)) else value

def add_resource(resource, amount):
    st.session_state[resource] += amount
    if resource == "gold":
        st.session_state.total_gold_collected += amount
    elif resource == "wood":
        st.session_state.total_wood_collected += amount
    elif resource == "stone":
        st.session_state.total_stone_collected += amount

def can_afford(cost):
    return all(st.session_state.get(resource, 0) >= amount for resource, amount in cost.items())

def spend(cost):
    for resource, amount in cost.items():
        st.session_state[resource] -= amount

def build_building(name, cost):
    if can_afford(cost):
        spend(cost)
        st.session_state.buildings[name] += 1
        if name == "House":
            st.session_state.citizens += 5
        st.session_state.build_notice = f"{name} built successfully!"
    else:
        st.session_state.build_notice = "Not enough resources. Gather more first."

def save_data():
    keys = list(DEFAULTS.keys())
    return {key: st.session_state[key] for key in keys}

# -------------------- SIDEBAR --------------------
with st.sidebar:
    st.markdown("# 👑 KingdomCraft")
    st.caption("BUILD YOUR LEGEND")
    st.divider()
    st.markdown("### 🏰 Your Realm")
    st.write(f"**Kingdom Level:** {st.session_state.kingdom_level}")
    st.write(f"**Citizens:** {st.session_state.citizens}")
    st.write(f"**Soldiers:** {st.session_state.soldiers}")
    st.divider()
    st.markdown("### 📜 Quick Guide")
    st.caption("Gather resources → build your town → train soldiers → grow your kingdom.")
    if st.button("🔄 Restart Kingdom", use_container_width=True):
        for key, value in DEFAULTS.items():
            st.session_state[key] = value.copy() if isinstance(value, (dict, list)) else value
        st.session_state.pop("build_notice", None)
        st.rerun()

# -------------------- HEADER --------------------
st.title("👑 KINGDOMCRAFT")
st.caption("A KINGDOM IS NOT BUILT IN A DAY. BUILD YOUR LEGEND.")
st.markdown("""
<div class="castle-banner">
    <div class="castle-emoji">🏰</div>
    <h1>THE ROYAL CASTLE</h1>
    <p>Your people look to you, mighty ruler. Gather, build, explore, and protect your realm.</p>
</div>
""", unsafe_allow_html=True)

# -------------------- RESOURCE BAR --------------------
st.subheader("💰 Kingdom Treasury")
resource_columns = st.columns(5)
resource_items = [
    ("🪙", "GOLD", "gold"),
    ("🪵", "WOOD", "wood"),
    ("🪨", "STONE", "stone"),
    ("🍎", "FOOD", "food"),
    ("⭐", "LEVEL", "kingdom_level"),
]
for col, (emoji, label, key) in zip(resource_columns, resource_items):
    with col:
        st.markdown(
            f'<div class="resource-card"><div class="resource-number">{emoji} {st.session_state[key]:,}</div>'
            f'<div class="resource-label">{label}</div></div>',
            unsafe_allow_html=True,
        )

st.write("")

# -------------------- GAME TABS --------------------
home_tab, gather_tab, build_tab, army_tab, quest_tab, map_tab, save_tab = st.tabs([
    "🏠 Kingdom", "⛏️ Gather", "🏗️ Build", "⚔️ Army", "📜 Missions", "🗺️ World", "💾 Save"
])

with home_tab:
    st.subheader("📊 Kingdom Overview")
    left, middle, right = st.columns(3)
    with left:
        st.markdown('<div class="game-card"><h3>👥 Citizens</h3><h2>' + str(st.session_state.citizens) + '</h2><p class="muted">Your growing population</p></div>', unsafe_allow_html=True)
    with middle:
        st.markdown('<div class="game-card"><h3>⚔️ Soldiers</h3><h2>' + str(st.session_state.soldiers) + '</h2><p class="muted">Defenders of your realm</p></div>', unsafe_allow_html=True)
    with right:
        total_buildings = sum(st.session_state.buildings.values())
        st.markdown('<div class="game-card"><h3>🏘️ Buildings</h3><h2>' + str(total_buildings) + '</h2><p class="muted">Structures in your kingdom</p></div>', unsafe_allow_html=True)

    st.markdown("### 🏘️ Your Buildings")
    if total_buildings == 0:
        st.info("Your land is waiting! Visit the Build tab to construct your first building.")
    else:
        cols = st.columns(3)
        for index, (name, count) in enumerate(st.session_state.buildings.items()):
            with cols[index % 3]:
                st.markdown(f'<div class="game-card"><h3>{name}</h3><h2>Level {count}</h2></div>', unsafe_allow_html=True)

    st.markdown("### 🌟 Kingdom Progress")
    progress = min(st.session_state.kingdom_level / 10, 1.0)
    st.progress(progress, text=f"Kingdom Level {st.session_state.kingdom_level} / 10")
    st.caption("Build and gather to prepare your kingdom for greater challenges.")

with gather_tab:
    st.subheader("⛏️ Gather Resources")
    st.write("Your workers are ready. Choose what they should collect.")
    g1, g2, g3, g4 = st.columns(4)
    with g1:
        st.markdown('<div class="game-card"><h3>🪙 Gold Mine</h3><p>+50 gold each trip</p></div>', unsafe_allow_html=True)
        if st.button("⛏️ Mine Gold +50", key="gather_gold", use_container_width=True):
            add_resource("gold", 50)
            st.success("You collected 50 gold!")
    with g2:
        st.markdown('<div class="game-card"><h3>🪵 Forest</h3><p>+25 wood each trip</p></div>', unsafe_allow_html=True)
        if st.button("🪓 Chop Wood +25", key="gather_wood", use_container_width=True):
            add_resource("wood", 25)
            st.success("You collected 25 wood!")
    with g3:
        st.markdown('<div class="game-card"><h3>🪨 Stone Quarry</h3><p>+20 stone each trip</p></div>', unsafe_allow_html=True)
        if st.button("🔨 Mine Stone +20", key="gather_stone", use_container_width=True):
            add_resource("stone", 20)
            st.success("You collected 20 stone!")
    with g4:
        st.markdown('<div class="game-card"><h3>🍎 Orchard</h3><p>+30 food each trip</p></div>', unsafe_allow_html=True)
        if st.button("🧺 Gather Food +30", key="gather_food", use_container_width=True):
            add_resource("food", 30)
            st.success("You collected 30 food!")
    st.divider()
    st.markdown("#### Current stock")
    st.write(f"🪙 Gold: **{st.session_state.gold:,}** · 🪵 Wood: **{st.session_state.wood:,}** · 🪨 Stone: **{st.session_state.stone:,}** · 🍎 Food: **{st.session_state.food:,}**")

with build_tab:
    st.subheader("🏗️ Build Your Kingdom")
    st.write("Spend resources to construct buildings. Houses welcome more citizens.")
    buildings = [
        ("Farm", "🌾", "Produces food for your people.", {"gold": 100, "wood": 50}),
        ("House", "🏠", "Adds 5 citizens to your kingdom.", {"gold": 120, "wood": 80}),
        ("Lumber Mill", "🪓", "A centre for your woodcutters.", {"gold": 150, "wood": 40, "stone": 30}),
        ("Quarry", "⛏️", "A stronger stone-gathering site.", {"gold": 150, "wood": 50, "stone": 40}),
        ("Barracks", "🏯", "Allows you to train soldiers.", {"gold": 200, "wood": 100, "stone": 100}),
    ]
    cols = st.columns(2)
    for index, (name, emoji, description, cost) in enumerate(buildings):
        with cols[index % 2]:
            st.markdown(f'<div class="game-card"><h3>{emoji} {name} · Level {st.session_state.buildings[name]}</h3><p>{description}</p><p><b>Cost:</b> ' + " · ".join(f"{k.title()}: {v}" for k, v in cost.items()) + '</p></div>', unsafe_allow_html=True)
            if st.button(f"Build {name}", key=f"build_{name}", use_container_width=True):
                if can_afford(cost):
                    build_building(name, cost)
                    st.success(st.session_state.build_notice)
                else:
                    st.error("Not enough resources for this building.")
    if "build_notice" in st.session_state:
        st.caption(st.session_state.build_notice)

    st.divider()
    st.markdown("### 👑 Upgrade the Castle")
    upgrade_cost = {"gold": 400 * st.session_state.kingdom_level, "wood": 200 * st.session_state.kingdom_level, "stone": 200 * st.session_state.kingdom_level}
    st.write("Upgrade cost: " + " · ".join(f"{k.title()}: {v:,}" for k, v in upgrade_cost.items()))
    if st.button("👑 Upgrade Kingdom Level", use_container_width=True):
        if can_afford(upgrade_cost):
            spend(upgrade_cost)
            st.session_state.kingdom_level += 1
            st.success(f"Your kingdom is now level {st.session_state.kingdom_level}!")
        else:
            st.error("You need more resources to upgrade your castle.")

with army_tab:
    st.subheader("⚔️ Royal Army")
    st.write("Train soldiers to protect your kingdom. You need a Barracks first.")
    a1, a2 = st.columns(2)
    with a1:
        st.markdown(f'<div class="game-card"><h3>🛡️ Soldiers</h3><h2>{st.session_state.soldiers}</h2><p class="muted">Ready to defend your lands</p></div>', unsafe_allow_html=True)
    with a2:
        st.markdown(f'<div class="game-card"><h3>🏯 Barracks</h3><h2>{st.session_state.buildings["Barracks"]}</h2><p class="muted">Training facilities</p></div>', unsafe_allow_html=True)
    soldier_cost = {"gold": 75, "food": 25}
    st.write("Training cost per soldier: 75 gold + 25 food")
    if st.button("⚔️ Train 1 Soldier", use_container_width=True):
        if st.session_state.buildings["Barracks"] < 1:
            st.error("Build a Barracks first!")
        elif can_afford(soldier_cost):
            spend(soldier_cost)
            st.session_state.soldiers += 1
            st.success("A new soldier has joined your army!")
        else:
            st.error("Not enough gold or food to train a soldier.")

with quest_tab:
    st.subheader("📜 Royal Missions")
    st.write("Complete challenges and claim rewards. Each mission can be claimed once.")
    missions = [
        ("first_gold", "🪙 The First Fortune", "Collect at least 600 gold.", st.session_state.total_gold_collected >= 100, {"gold": 150}),
        ("builder", "🏗️ Master Builder", "Construct 3 buildings.", sum(st.session_state.buildings.values()) >= 3, {"gold": 200, "wood": 100}),
        ("recruit", "⚔️ Call to Arms", "Train 3 soldiers.", st.session_state.soldiers >= 3, {"gold": 250, "food": 75}),
        ("explorer", "🗺️ The Explorer", "Reach kingdom level 2.", st.session_state.kingdom_level >= 2, {"gold": 300, "stone": 100}),
    ]
    for mission_id, title, description, completed, reward in missions:
        with st.container(border=True):
            m1, m2 = st.columns([3, 1])
            with m1:
                st.markdown(f"### {title}")
                st.write(description)
                st.caption("Reward: " + " · ".join(f"{k.title()} +{v}" for k, v in reward.items()))
            with m2:
                if mission_id in st.session_state.claimed_missions:
                    st.success("Claimed ✓")
                elif completed:
                    if st.button("Claim reward", key=f"claim_{mission_id}"):
                        for resource, amount in reward.items():
                            add_resource(resource, amount)
                        st.session_state.claimed_missions.append(mission_id)
                        st.success("Reward claimed!")
                        st.rerun()
                else:
                    st.info("In progress")

with map_tab:
    st.subheader("🗺️ The Known World")
    st.write("Explore new regions as your kingdom becomes stronger.")
    regions = [
        ("Greenfields", "🌳", "Your peaceful starting homeland.", 1),
        ("Misty Mountains", "🏔️", "A rugged land rich in stone.", 2),
        ("Whispering Woods", "🌲", "An ancient forest full of timber.", 3),
        ("Dragon's Reach", "🐉", "A dangerous frontier for powerful kingdoms.", 5),
    ]
    for region, emoji, description, required_level in regions:
        with st.container(border=True):
            c1, c2 = st.columns([3, 1])
            with c1:
                st.markdown(f"### {emoji} {region}")
                st.write(description)
                st.caption(f"Required kingdom level: {required_level}")
            with c2:
                if region in st.session_state.unlocked_regions:
                    st.success("Unlocked")
                elif st.session_state.kingdom_level >= required_level:
                    if st.button("Explore region", key=f"explore_{region}"):
                        st.session_state.unlocked_regions.append(region)
                        st.success(f"{region} discovered!")
                        st.rerun()
                else:
                    st.warning("Locked")

with save_tab:
    st.subheader("💾 Save Your Kingdom")
    st.write("Download a save file to keep a backup of your progress.")
    save_json = json.dumps(save_data(), indent=2)
    st.download_button(
        "⬇️ Download Kingdom Save",
        data=save_json,
        file_name="kingdomcraft_save.json",
        mime="application/json",
        use_container_width=True,
    )
    uploaded_save = st.file_uploader("Load a previous KingdomCraft save", type=["json"])
    if uploaded_save is not None:
        if st.button("📥 Load Save File"):
            try:
                loaded = json.load(uploaded_save)
                for key in DEFAULTS:
                    if key in loaded:
                        st.session_state[key] = loaded[key]
                st.success("Your kingdom save has been loaded!")
                st.rerun()
            except (json.JSONDecodeError, TypeError):
                st.error("That save file could not be read. Please choose a valid KingdomCraft save.")

st.divider()
st.markdown("<center>⚔️ KINGDOMCRAFT · RULE YOUR WORLD 👑</center>", unsafe_allow_html=True)
