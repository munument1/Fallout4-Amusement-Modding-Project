// P1NCoasterView: while the player rides, the first-person view takes the cart's own tilt (nose up and down, bank, upside down) and sits exactly
// in the cart.  Optional: without this file the ride works with a level view.
// Written for this project on CommonLibF4 (GPL-3.0 with its modding exception), so this source is under the same licence.
#include <F4SE/F4SE.h>
#include <RE/Fallout.h>
#include <cmath>
#include <atomic>

F4SE_PLUGIN_VERSION = []() noexcept {
	F4SE::PluginVersionData v{};
	v.PluginVersion({ 0, 1, 0, 0 });
	v.PluginName("P1NCoasterView");
	v.AuthorName("Party1noodle");
	v.UsesAddressLibrary(true);
	v.IsLayoutDependent(true);
	v.CompatibleVersions({ F4SE::RUNTIME_LATEST });
	return v;
}();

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
	std::atomic<float>         headUp{ 95.0f }, headOn{ 0.0f };
	std::atomic<int>           frames{ 0 };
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

	void Set(RE::TESCamera* a_camera)
	{
		Arms();
		const auto id = cartID.load();
		if (!id) return;
		auto* ref = RE::TESForm::GetFormByID<RE::TESObjectREFR>(id);
		auto* player = RE::PlayerCharacter::GetSingleton();
		auto* body = ref && !ref->IsDeleted() ? ref->Get3D() : nullptr;
		auto* root = a_camera ? a_camera->cameraRoot.get() : nullptr;
		if (body && onNode) body = body->GetObjectByName(node);
		if (!body || !player || !root) return;
		const float h = onNode ? heading.load() : player->data.angle.z, s = std::sin(h), c = std::cos(h);
		const Frame level{ { c, -s, 0 }, { s, c, 0 }, { 0, 0, 1 } }, cart = From(body->world.rotate), view = From(root->local.rotate);
		const V     was = root->local.translate, eye = body->world.translate + Put(cart, 0, headOn.load(), headUp.load());
		To({ Carry(level, cart, view.r), Carry(level, cart, view.f), Carry(level, cart, view.u) }, root->local.rotate);
		root->local.translate = eye;
		RE::NiUpdateData data{};
		root->Update(data);
		if (frames++ % 45 == 0)
			REX::INFO("outer {} h {:.2f} cart f {:.2f} {:.2f} {:.2f} u {:.2f} {:.2f} {:.2f} | view r {:.2f} {:.2f} {:.2f} f {:.2f} {:.2f} {:.2f} u {:.2f} {:.2f} {:.2f} | eye moved {:.1f} {:.1f} {:.1f}",
				outer.load(), h, cart.f.x, cart.f.y, cart.f.z, cart.u.x, cart.u.y, cart.u.z, view.r.x, view.r.y, view.r.z, view.f.x, view.f.y, view.f.z, view.u.x, view.u.y, view.u.z, eye.x - was.x, eye.y - was.y, eye.z - was.z);
	}

	void FirstPersonUpdate(RE::TESCameraState* a_state, RE::BSTSmartPointer<RE::TESCameraState>& a_next)
	{
		update(a_state, a_next);
		if (!outer) Set(a_state->camera);
	}
	void CameraUpdate(RE::TESCamera* a_camera)
	{
		outer = true;
		camera(a_camera);
		if (!cartID && hid) Arms();
		if (a_camera->currentState && a_camera->currentState->id == RE::CameraState::kFirstPerson) Set(a_camera);
	}

	bool Follow(std::monostate, RE::TESObjectREFR* a_cart, float a_up, float a_on)
	{
		if (!a_cart || !update) return false;
		cartID = 0; onNode = false; headUp = a_up; headOn = a_on; frames = 0; cartID = a_cart->GetFormID();
		REX::INFO("follow {:08X}", a_cart->GetFormID());
		return true;
	}
	bool FollowNode(std::monostate, RE::TESObjectREFR* a_ride, RE::BSFixedString a_node, float a_heading)
	{
		auto* body = a_ride && update ? a_ride->Get3D() : nullptr;
		if (!body || !body->GetObjectByName(a_node)) return false;
		cartID = 0; node = a_node; heading = a_heading * 0.017453293f; onNode = true; headUp = 0.0f; headOn = 0.0f; frames = 0; cartID = a_ride->GetFormID();
		REX::INFO("follow {:08X} {}", a_ride->GetFormID(), a_node.c_str());
		return true;
	}
	void Release(std::monostate) { cartID = 0; REX::INFO("release after {} frames", frames.load()); }

	bool Bind(RE::BSScript::IVirtualMachine* a_vm)
	{
		a_vm->BindNativeMethod("P1NRCView", "Follow", Follow);
		a_vm->BindNativeMethod("P1NRCView", "FollowNode", FollowNode);
		a_vm->BindNativeMethod("P1NRCView", "Release", Release);
		return true;
	}
	void Message(F4SE::MessagingInterface::Message* a_msg)
	{
		if (a_msg->type == F4SE::MessagingInterface::kGameDataReady && !update) {
			REL::Relocation<std::uintptr_t> table{ RE::VTABLE::FirstPersonState[0] };
			update = reinterpret_cast<Update_t>(table.write_vfunc(0x0B, FirstPersonUpdate));
			REL::Relocation<std::uintptr_t> own{ RE::VTABLE::PlayerCamera[0] };
			camera = reinterpret_cast<Camera_t>(own.write_vfunc(0x03, CameraUpdate));
			REX::INFO("view hooks in place");
		}
		if (a_msg->type == F4SE::MessagingInterface::kPreLoadGame || a_msg->type == F4SE::MessagingInterface::kNewGame) cartID = 0;
	}
}

F4SE_PLUGIN_LOAD(const F4SE::LoadInterface* a_f4se)
{
	F4SE::Init(a_f4se);
	return F4SE::GetMessagingInterface()->RegisterListener(Message) && F4SE::GetPapyrusInterface()->Register(Bind);
}
