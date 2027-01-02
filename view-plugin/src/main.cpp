// P1NCoasterView: while the player rides, the first-person view takes the cart's own tilt (nose up and down, bank, upside down) and sits exactly
// in the cart.  Optional: without this file the ride works with a level view.
// Written for this project on CommonLibF4 (GPL-3.0 with its modding exception), so this source is under the same licence.
#include <F4SE/F4SE.h>
#include <RE/Fallout.h>
#include <cmath>
#include <atomic>
#include <mutex>
#include <shared_mutex>
#include <vector>

// One file for the three flat releases: F4SE 0.7 and later reads this record, F4SE 0.6.23 (game 1.10.163) asks F4SEPlugin_Query.
F4SE_EXPORT constinit auto F4SEPlugin_Version = [] {
	F4SE::PluginVersionData v{};
	v.PluginVersion({ 0, 6, 0, 0 });
	v.PluginName("P1NCoasterView");
	v.AuthorName("Party1noodle");
	v.UsesAddressLibrary(true);
	v.UsesAddressLibraryAE(true);
	v.IsLayoutDependent(true);
	v.IsLayoutDependentAE(true);
	v.CompatibleVersions({ F4SE::RUNTIME_1_10_984, F4SE::RUNTIME_1_11_240 });
	return v;
}();
F4SE_EXPORT bool F4SEAPI F4SEPlugin_Query(const F4SE::QueryInterface* a_f4se, F4SE::PluginInfo* a_info)
{
	a_info->infoVersion = F4SE::PluginInfo::kVersion;
	a_info->name = "P1NCoasterView";
	a_info->version = F4SEPlugin_Version.pluginVersion;
	return !a_f4se->IsEditor() && a_f4se->RuntimeVersion() == F4SE::RUNTIME_1_10_163;
}

namespace
{
	using V = RE::NiPoint3;
	// Three axes of a frame, each given in the world: right, forward, up.  The game keeps them as the rows of its matrix.
	struct Frame
	{
		V r, f, u;
	};
	Frame From(const RE::NiMatrix3& m) { return { { m[0][0], m[0][1], m[0][2] }, { m[1][0], m[1][1], m[1][2] }, { m[2][0], m[2][1], m[2][2] } }; }
	void  To(const Frame& a, RE::NiMatrix3& m)
	{
		const V* q[]{ &a.r, &a.f, &a.u };
		for (int i = 0; i < 3; ++i) m[i][0] = q[i]->x, m[i][1] = q[i]->y, m[i][2] = q[i]->z;
	}
	float Dot(const V& a, const V& b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
	V     Put(const Frame& a, float x, float y, float z) { return { a.r.x * x + a.f.x * y + a.u.x * z, a.r.y * x + a.f.y * y + a.u.y * z, a.r.z * x + a.f.z * y + a.u.z * z }; }
	// v as seen from `level`, laid out again in `cart`
	V Carry(const Frame& level, const Frame& cart, const V& v) { return Put(cart, Dot(level.r, v), Dot(level.f, v), Dot(level.u, v)); }

	std::atomic<std::uint32_t> cartID{ 0 };
	std::atomic<float>         headUp{ 95.0f }, headOn{ 0.0f }, headSide{ 0.0f }, headTurn{ 0.0f };
	std::atomic<bool>          onNode{ false };        // the ride moves inside its model: read that node, and let the mouse turn away from the heading at the start
	std::atomic<float>         heading{ 0.0f };
	RE::BSFixedString          node;                   // written before cartID is set, read only while it is set

	using Update_t = void (*)(RE::TESCameraState*, RE::BSTSmartPointer<RE::TESCameraState>&);
	using Camera_t = void (*)(RE::TESCamera*);
	Update_t update{ nullptr };
	Camera_t camera{ nullptr };
	std::atomic<bool> outer{ false };      // the camera's own update runs through the hook: it comes last, so the view is set there

	std::atomic<bool> hid{ false };        // the first-person arms, open at the cuffs, would float in front of a steep view
	void Arms()
	{
		const bool want = cartID.load() != 0;
		if (!want && !hid) return;
		auto* player = RE::PlayerCharacter::GetSingleton();
		if (auto* arms = player ? player->firstPerson3D.get() : nullptr) arms->SetAppCulled(want);
		hid = want;
	}

	// Whether the view really is in the seat: counted here, asked by the scripts, written to the log once a ride.
	std::atomic<std::uint32_t> sets{ 0 };
	std::atomic<bool>          held{ false };      // since the ride began the view was still in the seat at the end of a frame
	std::atomic<std::uint32_t> ticks{ 0 };         // looks at the end of a frame; none at all where no call once a frame could be had
	std::atomic<bool>          late{ false };      // this game needs the setting at the end of the frame
	std::atomic<bool>          told{ true };
	std::atomic<const char*>   missing{ "nothing" };      // what was not there when the view could not be set, for the log
	V                          lastEye{};
	RE::NiMatrix3              ownLook{};          // the game's own view, before it was tilted with the ride
	bool Kept(const RE::NiAVObject* a_root)
	{
		const V d = a_root->local.translate - lastEye;
		return sets && Dot(d, d) < 0.0001f;
	}
	// Everything but the free camera, which belongs to photographers.  The seat must not depend on the game having changed to first person.
	bool Ours(const RE::TESCamera* a_camera) { return a_camera && a_camera->currentState && a_camera->currentState->id != RE::CameraState::kFree; }

	void Set(RE::TESCamera* a_camera, const char* a_from)
	{
#ifdef P1N_NO_CAMERA_HOOK      // a build for testing the setting at the end of the frame, as if the game undid what the hooks set
		if (a_from[0] != 'f') return;
#endif
		Arms();
		const auto id = cartID.load();
		if (!id) return;
		auto* ref = RE::TESForm::GetFormByID<RE::TESObjectREFR>(id);
		auto* player = RE::PlayerCharacter::GetSingleton();
		auto* body = ref && !ref->IsDeleted() ? ref->Get3D() : nullptr;
		auto* root = a_camera ? a_camera->cameraRoot.get() : nullptr;
		if (body && onNode) body = body->GetObjectByName(node);
		if (!body || !player || !root) { missing = !ref ? "the ride" : !root ? "the camera" : !player ? "the player" : "the ride's model or seat"; return; }
		if (!Kept(root)) ownLook = root->local.rotate;      // where it still stands as it was left, the tilt is not added to the tilt
		const float h = onNode ? heading.load() : player->data.angle.z, s = std::sin(h), c = std::cos(h);
		const Frame level{ { c, -s, 0 }, { s, c, 0 }, { 0, 0, 1 } }, own = From(body->world.rotate), view = From(ownLook);
		const float t = headTurn, ts = std::sin(t), tc = std::cos(t);      // the rider may look another way than the node
		const Frame cart{ Put(own, tc, -ts, 0), Put(own, ts, tc, 0), own.u };
		const V     was = root->local.translate, eye = body->world.translate + Put(own, headSide.load(), headOn.load(), headUp.load());
		To({ Carry(level, cart, view.r), Carry(level, cart, view.f), Carry(level, cart, view.u) }, root->local.rotate);
		root->local.translate = eye;
		RE::NiUpdateData data{};
		root->Update(data);
		lastEye = eye;
		++sets;
		if (!told.exchange(true)) F4SE::log::info("view in the seat, from the {}, camera state {}", a_from, a_camera->currentState ? static_cast<int>(a_camera->currentState->id.underlying()) : -1);
	}
	// Once a frame, before it is drawn: is the camera still in the seat?  On some releases the game may move it again after our hooks, or never
	// come through the last of them.  When it was found elsewhere for several frames in a row it is put back here, in every frame of the ride.
	void Tick()
	{
		static int missed = 0;
		if (!cartID) { missed = 0; return; }
		++ticks;
		auto* camera_ = RE::PlayerCamera::GetSingleton();
		auto* root = Ours(camera_) ? camera_->cameraRoot.get() : nullptr;
		if (!root) return;
		if (!late)
		{
			if (Kept(root)) { held = true; missed = 0; return; }
			if (++missed < 6) return;
			late = true;
			F4SE::log::info("the game moves the camera after the hooks: the seat is set once a frame instead");
		}
		const auto before = sets.load();
		Set(camera_, "frame");
		held = sets != before;
	}

	// Passengers: people who sit (or a dog that stands) somewhere on the ground are drawn in a seat of the ride instead.  Only their picture is
	// moved, after the game has posed them, so they lean and turn over with the ride and nothing about the actors themselves changes.
	struct Guest
	{
		std::uint32_t     who, ride;
		RE::BSFixedString node;
		V                 at;
		float             turn;
		std::int32_t      pose;      // 0 sits as on a chair, 1 stands with the feet at the place, 2 sits astride
		const void*       still{ nullptr };      // the body whose coat is at rest
	};
	std::vector<Guest> guests;
	std::mutex         guard;
	// The game lays out a body more than once in a frame, in several places.  So the wish is kept with the body's own node, and whenever the
	// game works out where that node is, our answer stands instead; everything below the node follows by itself.
	struct Wish
	{
		RE::NiPointer<RE::NiAVObject> body;
		RE::NiMatrix3                rotate;
		V                            translate;
	};
	Wish             wishes[64];
	std::atomic<int>  wished{ 0 };
	std::shared_mutex worldLock;
	void ClearWishes()
	{
		const std::scoped_lock lock{ worldLock };
		wished = 0;
		for (auto& w : wishes) w.body = nullptr;
	}
	using World_t = void (*)(RE::NiAVObject*, RE::NiUpdateData*);
	std::pair<std::uintptr_t, World_t> worlds[16];
	std::atomic<int> classes{ 0 };      // class of node -> what it did before
	void World(RE::NiAVObject* a_node, RE::NiUpdateData* a_data)
	{
		const auto table = *reinterpret_cast<std::uintptr_t*>(a_node);
		World_t original = nullptr;
		// Entries are only ever added, and counted once they are complete, so looking them up needs no lock.
		for (int i = 0, n = classes; i < n; ++i)
			if (worlds[i].first == table) original = worlds[i].second;
		if (original) original(a_node, a_data);
		if (!wished) return;
		const std::shared_lock lock{ worldLock };
		for (int i = 0; i < wished; ++i)
			if (wishes[i].body.get() == a_node) {
				a_node->world.rotate = wishes[i].rotate;
				a_node->world.translate = wishes[i].translate;
				break;
			}
	}
	// Caller holds worldLock. World never acquires guard.
	void Watch(RE::NiAVObject* a_body)
	{
		const auto table = *reinterpret_cast<std::uintptr_t*>(a_body);
		const int n = classes;
		for (int i = 0; i < n; ++i)
			if (worlds[i].first == table) return;
		if (n == 16) return;
		const auto old = reinterpret_cast<World_t>(reinterpret_cast<std::uintptr_t*>(table)[0x34]);
		worlds[n] = { table, old };
		classes = n + 1;
		REL::Relocation<std::uintptr_t>(table).write_vfunc(0x34, World);
	}
	// Point a bone at its child in the given direction of the seat, by the shortest turn.  Done again on a bone that already points there it does
	// nothing: the game does not pose a far or slow body anew in every frame, and a turn added each time would fold its legs up backwards.
	void Point(RE::NiAVObject* a_bone, RE::NiAVObject* a_child, const Frame& a_seat, const V& a_to)
	{
		const V     d = a_child->world.translate - a_bone->world.translate, t = Put(a_seat, a_to.x, a_to.y, a_to.z);
		const float ld = std::sqrt(Dot(d, d)), lt = std::sqrt(Dot(t, t));
		if (ld < 0.01f || lt < 0.01f) return;
		const V     a{ d.x / ld, d.y / ld, d.z / ld }, b{ t.x / lt, t.y / lt, t.z / lt };
		const float c = Dot(a, b);
		if (c > 0.99999f || c < -0.999f) return;
		const V     k{ a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x };
		const float q = 1.0f / (1.0f + c);
		const auto  move = [&](const V& v) {
			const float e = Dot(k, v) * q;
			return V{ v.x * c + k.y * v.z - k.z * v.y + k.x * e, v.y * c + k.z * v.x - k.x * v.z + k.y * e, v.z * c + k.x * v.y - k.y * v.x + k.z * e };
		};
		const Frame w = From(a_bone->world.rotate), p = From(a_bone->parent->world.rotate);
		const auto  in = [&](const V& v) { return V{ Dot(v, p.r), Dot(v, p.f), Dot(v, p.u) }; };
		To(Frame{ in(move(w.r)), in(move(w.f)), in(move(w.u)) }, a_bone->local.rotate);
		RE::NiUpdateData data{};
		a_bone->Update(data);
	}
	// On a horse: the thighs point ahead, down and out to their side, the calves hang down along its flanks.
	void Astride(RE::NiAVObject* a_body, const Frame& a_seat)
	{
		static const RE::BSFixedString name[2][3]{ { "LLeg_Thigh", "LLeg_Calf", "LLeg_Foot" }, { "RLeg_Thigh", "RLeg_Calf", "RLeg_Foot" } };
		for (int i = 0; i < 2; ++i) {
			RE::NiAVObject* b[3]{};
			for (int k = 0; k < 3; ++k) b[k] = a_body->GetObjectByName(name[i][k]);
			if (!b[0] || !b[1] || !b[2] || !b[0]->parent || !b[1]->parent) continue;
			const float s = i ? 1.0f : -1.0f;
			Point(b[0], b[1], a_seat, { 0.473f * s, 0.662f, -0.581f });
			Point(b[1], b[2], a_seat, { -0.22f * s, -0.36f, -0.91f });
		}
	}
	// A coat is moved by the cloth physics, which would chase the body between where it sits and where it is drawn.  On a ride it keeps its folds.
	void Cloth(RE::NiAVObject* a_object, RE::hclBSWorld* a_world, int& a_count)
	{
		static const auto table = REL::Relocation<std::uintptr_t>(RE::VTABLE::BSClothExtraData[0]).address();
		if (!a_object) return;
		if (a_object->extra)
			for (auto* e : *a_object->extra)
				if (e && *reinterpret_cast<std::uintptr_t*>(e) == table) {
					static_cast<RE::BSClothExtraData*>(e)->SetWorld(a_world);
					++a_count;
				}
		if (auto* n = a_object->IsNode())
			for (auto& c : n->children) Cloth(c.get(), a_world, a_count);
	}
	std::vector<std::uint32_t> risen;      // those who got up: their coats move again.  Under guard, like the guests
	// Only from the game's own frame, when no cloth is being worked out.
	void Coats()
	{
		const std::scoped_lock l{ guard };
		for (auto& g : guests) {
			auto* who = RE::TESForm::GetFormByID<RE::Actor>(g.who);
			auto* body = who ? who->Get3D() : nullptr;
			if (!body || body == g.still) continue;
			g.still = body;
			int n = 0;
			Cloth(body, nullptr, n);
			if (n) F4SE::log::info("coat of {:08X} at rest, {}", g.who, n);
		}
		for (const auto id : risen) {
			auto* who = RE::TESForm::GetFormByID<RE::Actor>(id);
			auto* body = who ? who->Get3D() : nullptr;
			auto* cell = who ? who->GetParentCell() : nullptr;
			auto* world = cell ? cell->GetbhkWorld() : nullptr;
			int   n = 0;
			if (body && world) Cloth(body, world->clothWorld.get(), n);
			if (n) F4SE::log::info("coat of {:08X} moves again, {}", id, n);
		}
		risen.clear();
	}
	// Turn a bone, and all below it, about the seat's own right axis; more than nothing lifts what hangs down to the front.
	void Lift(RE::NiAVObject* a_bone, const Frame& a_seat, float a_angle)
	{
		const float s = std::sin(a_angle), c = std::cos(a_angle);
		const auto  move = [&](const V& v) {
			const float x = Dot(v, a_seat.r), y = Dot(v, a_seat.f), z = Dot(v, a_seat.u);
			return Put(a_seat, x, y * c - z * s, z * c + y * s);
		};
		const Frame w = From(a_bone->world.rotate), p = From(a_bone->parent->world.rotate);
		const auto  in = [&](const V& v) { return V{ Dot(v, p.r), Dot(v, p.f), Dot(v, p.u) }; };
		To(Frame{ in(move(w.r)), in(move(w.f)), in(move(w.u)) }, a_bone->local.rotate);
		RE::NiUpdateData data{};
		a_bone->Update(data);
	}
	// Now and then somebody counts as seated while the body still stands.  Stretched legs are bent then; those of a seated body are left alone.
	void Bend(RE::NiAVObject* a_body, const Frame& a_seat)
	{
		static const RE::BSFixedString name[2][3]{ { "LLeg_Thigh", "LLeg_Calf", "LLeg_Foot" }, { "RLeg_Thigh", "RLeg_Calf", "RLeg_Foot" } };
		for (auto& leg : name) {
			RE::NiAVObject* b[3]{};
			for (int i = 0; i < 3; ++i) b[i] = a_body->GetObjectByName(leg[i]);
			if (!b[0] || !b[1] || !b[2] || !b[0]->parent || !b[1]->parent) continue;
			for (int i = 0; i < 2; ++i) {
				const V     d = b[i + 1]->world.translate - b[i]->world.translate;
				const float f = Dot(d, a_seat.f), u = Dot(d, a_seat.u), now = std::atan2(f, -u);      // 0 hangs down, a quarter turn points ahead
				if (i == 0 && now < 0.85f) Lift(b[i], a_seat, 1.45f - now);
				if (i == 1 && now > 0.75f) Lift(b[i], a_seat, 0.05f - now);
			}
		}
	}
	void Guests()
	{
		const std::scoped_lock l{ guard };
		int       n = 0;
		for (auto& g : guests) {
			auto* form = RE::TESForm::GetFormByID(g.who);
			auto* who = form ? form->IsReference() ? static_cast<RE::TESObjectREFR*>(form) : nullptr : nullptr;      // an actor is one too, though its form type is another
			auto* ride = RE::TESForm::GetFormByID<RE::TESObjectREFR>(g.ride);
			if (!who || !ride || who->IsDeleted() || ride->IsDeleted()) continue;
			auto* body = who->Get3D();
			auto* place = ride->Get3D();
			if (place) place = place->GetObjectByName(g.node);
			if (!body || !place) continue;
			const float ts = std::sin(g.turn), tc = std::cos(g.turn);
			const Frame own = From(place->world.rotate), seat{ Put(own, tc, -ts, 0), Put(own, ts, tc, 0), own.u }, was = From(body->world.rotate);
			V           off{ 0, 0, 0 };
			if (g.pose != 1) {
				static const RE::BSFixedString hips{ "Pelvis" };
				if (auto* bone = body->GetObjectByName(hips)) {
					const V d = bone->world.translate - body->world.translate;
					off = { Dot(was.r, d), Dot(was.f, d), Dot(was.u, d) };
				} else
					off = { 0, 0, 45.0f };
			}
			const V to = place->world.translate + Put(own, g.at.x, g.at.y, g.at.z) - Put(seat, off.x, off.y, off.z);
			if (n < 64) {
				const std::scoped_lock lock{ worldLock };
				auto& w = wishes[n];
				To(seat, w.rotate);
				w.translate = to;
				Watch(body);
				w.body = RE::NiPointer<RE::NiAVObject>{ body };
				wished = std::max(wished.load(), ++n);
			}
			To(seat, body->local.rotate);
			body->local.translate = to;
			RE::NiUpdateData data{};
			body->Update(data);
			if (g.pose == 0) Bend(body, seat);
			if (g.pose == 2) Astride(body, seat);
		}
		const std::scoped_lock lock{ worldLock };
		for (int i = n; i < wished; ++i) wishes[i].body = nullptr;
		wished = n;
	}

	void FirstPersonUpdate(RE::TESCameraState* a_state, RE::BSTSmartPointer<RE::TESCameraState>& a_next)
	{
		update(a_state, a_next);
		if (!outer) Set(a_state->camera, "state");
	}
	void CameraUpdate(RE::TESCamera* a_camera)
	{
		outer = true;
		Guests();
		camera(a_camera);
		if (!cartID && hid) Arms();
		if (Ours(a_camera)) Set(a_camera, "camera");
	}

	// The passengers do not depend on the kind of camera: they are placed after every update of the player.
	using Player_t = void (*)(RE::Actor*, float);
	Player_t player_{ nullptr };
	void PlayerUpdate(RE::Actor* a_player, float a_delta)
	{
		player_(a_player, a_delta);
		Guests();
	}

	bool Follow(std::monostate, RE::TESObjectREFR* a_cart, float a_up, float a_on)
	{
		if (!a_cart || !update) return false;
		cartID = 0; onNode = false; headUp = a_up; headOn = a_on; headSide = 0.0f; headTurn = 0.0f; cartID = a_cart->GetFormID();
		told = false; held = false; sets = 0;
		F4SE::log::info("follow {:08X}", a_cart->GetFormID());
		return true;
	}
	// x, y, z: the eyes, measured in the node; turn: degrees to the right of the node's own forward
	bool FollowPlace(std::monostate, RE::TESObjectREFR* a_ride, RE::BSFixedString a_node, float a_heading, float a_x, float a_y, float a_z, float a_turn)
	{
		auto* body = a_ride && update ? a_ride->Get3D() : nullptr;
		if (!body || !body->GetObjectByName(a_node)) return false;
		cartID = 0; node = a_node; heading = a_heading * 0.017453293f; onNode = true; headUp = a_z; headOn = a_y; headSide = a_x; headTurn = a_turn * 0.017453293f; cartID = a_ride->GetFormID();
		told = false; held = false; sets = 0;
		F4SE::log::info("follow {:08X} {}", a_ride->GetFormID(), a_node.c_str());
		return true;
	}
	bool Seat(std::monostate, RE::TESObjectREFR* a_who, RE::TESObjectREFR* a_ride, RE::BSFixedString a_node, float a_x, float a_y, float a_z, float a_turn, std::int32_t a_pose)
	{
		auto* body = a_who && a_ride && update ? a_ride->Get3D() : nullptr;
		if (!body || !body->GetObjectByName(a_node)) return false;
		const std::scoped_lock l{ guard };
		std::erase_if(guests, [&](const Guest& g) { return g.who == a_who->GetFormID(); });
		if (guests.size() >= 64) return false;
		guests.push_back({ a_who->GetFormID(), a_ride->GetFormID(), a_node, { a_x, a_y, a_z }, a_turn * 0.017453293f, a_pose });
		auto* own = a_who->Get3D();
		F4SE::log::info("seat {:08X} on {:08X} {} hips {}", a_who->GetFormID(), a_ride->GetFormID(), a_node.c_str(), own && own->GetObjectByName(RE::BSFixedString("Pelvis")));
		return true;
	}
	bool Ready(std::monostate) { return update != nullptr; }
	bool Seen(std::monostate)
	{
		const bool yes = cartID && (held || (!ticks && sets));
		if (!yes) {
			auto* c = RE::PlayerCamera::GetSingleton();
			F4SE::log::warn("the view did not go to the seat: camera state {}, set {} times but not kept, missing: {}", c && c->currentState ? static_cast<int>(c->currentState->id.underlying()) : -1, sets.load(), missing.load());
		}
		return yes;
	}
	void Unseat(std::monostate, RE::TESObjectREFR* a_ride)
	{
		const std::scoped_lock l{ guard };
		F4SE::log::info("unseat, guests {}", guests.size());
		for (auto& g : guests)
			if (g.still && (!a_ride || g.ride == a_ride->GetFormID())) risen.push_back(g.who);
		std::erase_if(guests, [&](const Guest& g) { return !a_ride || g.ride == a_ride->GetFormID(); });
		ClearWishes();
	}
	bool FollowNode(std::monostate a_self, RE::TESObjectREFR* a_ride, RE::BSFixedString a_node, float a_heading) { return FollowPlace(a_self, a_ride, a_node, a_heading, 0, 0, 0, 0); }
	void Release(std::monostate) { cartID = 0; }

	bool Bind(RE::BSScript::IVirtualMachine* a_vm)
	{
		a_vm->BindNativeMethod("P1NRCView", "Follow", Follow);
		a_vm->BindNativeMethod("P1NRCView", "FollowNode", FollowNode);
		a_vm->BindNativeMethod("P1NRCView", "FollowPlace", FollowPlace);
		a_vm->BindNativeMethod("P1NRCView", "Release", Release);
		a_vm->BindNativeMethod("P1NRCView", "Seat", Seat);
		a_vm->BindNativeMethod("P1NRCView", "Unseat", Unseat);
		a_vm->BindNativeMethod("P1NRCView", "Ready", Ready);
		a_vm->BindNativeMethod("P1NRCView", "Seen", Seen);
		return true;
	}
	// F4SE for 1.10.163 has no task that stays; there a call the game makes once a frame is led through here.
	bool frameTask = true;
	using Frame_t = void (*)(void*);
	Frame_t frame{ nullptr };
	void OnFrame(void* a_object)
	{
		Coats();
		Guests();
		Tick();
		frame(a_object);
	}
	void HookFrame()
	{
		const auto& site = RE::HookSites::OnIdleDemoteQueuedActors;
		const auto  address = site.address();
		if (!address || *reinterpret_cast<const std::uint8_t*>(address) != 0xE8) {
			F4SE::log::error("no call once a frame here");
			return;
		}
		frame = reinterpret_cast<Frame_t>(F4SE::GetTrampoline().write_call<5>(address, &OnFrame));
	}
	void Message(F4SE::MessagingInterface::Message* a_msg)
	{
		if (a_msg->type == F4SE::MessagingInterface::kGameDataReady && !update) {
			REL::Relocation<std::uintptr_t> table{ RE::VTABLE::FirstPersonState[0] };
			update = reinterpret_cast<Update_t>(table.write_vfunc(0x0B, FirstPersonUpdate));
			REL::Relocation<std::uintptr_t> own{ RE::VTABLE::PlayerCamera[0] };
			camera = reinterpret_cast<Camera_t>(own.write_vfunc(0x03, CameraUpdate));
			REL::Relocation<std::uintptr_t> walk{ RE::VTABLE::PlayerCharacter[0] };
			player_ = reinterpret_cast<Player_t>(walk.write_vfunc(0xCF, PlayerUpdate));
			// neither the camera's nor the player's own update can be relied on for the passengers, so F4SE calls us once a frame
			if (frameTask && F4SE::TaskInterface::HasTaskPermanent())
				F4SE::GetTaskInterface()->AddTaskPermanent([]() {
					Coats();
					Guests();
					Tick();
				});
			F4SE::log::info("view hooks in place, frame {}", frame ? "call" : F4SE::TaskInterface::HasTaskPermanent() ? "task" : "none");
		}
		if (a_msg->type == F4SE::MessagingInterface::kPreLoadGame || a_msg->type == F4SE::MessagingInterface::kNewGame) {
			cartID = 0;
			const std::scoped_lock l{ guard };
			guests.clear();
			risen.clear();
			ClearWishes();
		}
	}
}

F4SE_PLUGIN_LOAD(const F4SE::LoadInterface* a_f4se)
{
#ifdef P1N_NO_CAMERA_HOOK
	const bool task = false;
#else
	const bool task = a_f4se->RuntimeVersion() != F4SE::RUNTIME_1_10_163;
#endif
	frameTask = task;
	F4SE::Init(a_f4se, F4SE::InitInfo{ .trampoline = !task, .trampolineSize = 14 });
	F4SE::log::info("P1NCoasterView 0.6.0, game {}, F4SE {}", a_f4se->RuntimeVersion().string(), a_f4se->F4SEVersion().string());
	if (!task) HookFrame();
	return F4SE::GetMessagingInterface()->RegisterListener(Message) && F4SE::GetPapyrusInterface()->Register(Bind);
}
