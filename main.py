# ============================================================
# ✅ ALL REMAINING HANDLERS — COMPLETE WORKING CODE
# ============================================================

# ---------- OWNER HOME / REFRESH ----------
@R.callback_query(F.data == "owner:home")
async def owner_home(cq: CallbackQuery, state: FSMContext):
    await state.clear()
    d = load()
    if not is_owner(cq.from_user.id, d):
        await cq.answer("🚫 Owner only!", show_alert=True)
        return
    await cq.message.edit_text(owner_panel_text(d), reply_markup=owner_kb(d), parse_mode="HTML")

@R.callback_query(F.data == "owner:refresh")
async def owner_refresh(cq: CallbackQuery, state: FSMContext):
    d = load()
    if not is_owner(cq.from_user.id, d):
        await cq.answer("🚫 Owner only!", show_alert=True)
        return
    await cq.answer("🔄 Refreshed!")
    await cq.message.edit_text(owner_panel_text(d), reply_markup=owner_kb(d), parse_mode="HTML")

# ---------- ADMIN HOME / REFRESH ----------
@R.callback_query(F.data == "admin:home")
async def admin_home(cq: CallbackQuery, state: FSMContext):
    await state.clear()
    d = load()
    if not is_admin(cq.from_user.id, d):
        await cq.answer("🚫 Admin only!", show_alert=True)
        return
    await cq.message.edit_text(admin_panel_text(d), reply_markup=admin_kb(d), parse_mode="HTML")

@R.callback_query(F.data == "admin:refresh")
async def admin_refresh(cq: CallbackQuery, state: FSMContext):
    d = load()
    if not is_admin(cq.from_user.id, d):
        await cq.answer("🚫 Admin only!", show_alert=True)
        return
    await cq.answer("🔄 Refreshed!")
    await cq.message.edit_text(admin_panel_text(d), reply_markup=admin_kb(d), parse_mode="HTML")

# ---------- USER HOME / CANCEL ----------
@R.callback_query(F.data == "user:home")
async def user_home(cq: CallbackQuery, state: FSMContext):
    await state.clear()
    d = load()
    uid = cq.from_user.id
    await cq.message.edit_text(user_home_text(uid, d), reply_markup=user_kb(), parse_mode="HTML")

@R.callback_query(F.data == "user:cancel")
async def user_cancel(cq: CallbackQuery, state: FSMContext):
    await state.clear()
    d = load()
    await cq.message.edit_text(user_home_text(cq.from_user.id, d), reply_markup=user_kb(), parse_mode="HTML")

# ---------- NOOP ----------
@R.callback_query(F.data == "noop")
async def noop_cb(cq: CallbackQuery):
    await cq.answer()

# ---------- FREE MODE ON/OFF ----------
@R.callback_query(F.data == "owner:free:on")
async def owner_free_on(cq: CallbackQuery, state: FSMContext):
    d = load()
    if not is_owner(cq.from_user.id, d):
        await cq.answer("🚫 Owner only!", show_alert=True)
        return
    d["free_mode"] = True
    save(d)
    log_activity(d, "free_mode_on", cq.from_user.id)
    await cq.answer("🟢 Free mode ON!")
    await cq.message.edit_text(owner_panel_text(d), reply_markup=owner_kb(d), parse_mode="HTML")

@R.callback_query(F.data == "owner:free:off")
async def owner_free_off(cq: CallbackQuery, state: FSMContext):
    d = load()
    if not is_owner(cq.from_user.id, d):
        await cq.answer("🚫 Owner only!", show_alert=True)
        return
    d["free_mode"] = False
    save(d)
    log_activity(d, "free_mode_off", cq.from_user.id)
    await cq.answer("🔴 Free mode OFF!")
    await cq.message.edit_text(owner_panel_text(d), reply_markup=owner_kb(d), parse_mode="HTML")

# ---------- FIREBASE MENU ----------
@R.callback_query(F.data.startswith("owner:fb:menu:"))
async def owner_fb_menu(cq: CallbackQuery, state: FSMContext):
    d = load()
    if not is_owner(cq.from_user.id, d):
        await cq.answer("🚫 Owner only!", show_alert=True)
        return
    page = int(cq.data.split(":")[-1])
    fbs = d.get("firebases", [])
    await cq.message.edit_text(
        f"{em(EMOJI_FIRE, '🔥')} <b>Firebase Manager</b>\n\nTotal DBs: <b>{len(fbs)}</b>",
        reply_markup=fb_menu_kb(d, page), parse_mode="HTML"
    )

@R.callback_query(F.data == "owner:fb:add")
async def owner_fb_add_start(cq: CallbackQuery, state: FSMContext):
    d = load()
    if not is_owner(cq.from_user.id, d):
        await cq.answer("🚫 Owner only!", show_alert=True)
        return
    await state.set_state(S.add_firebase)
    await cq.message.edit_text(
        f"{em(EMOJI_FIRE, '🔥')} <b>Add Firebase</b>\n\n"
        f"Firebase URL aur label bhejo is format mein:\n"
        f"<code>https://your-project.firebaseio.com | MyDB1</code>\n\n"
        f"Ya sirf URL bhejo (label auto-generate hoga):\n"
        f"<code>https://your-project.firebaseio.com</code>",
        reply_markup=kb([(f"{sc('cancel')}", "owner:fb:menu:0")]),
        parse_mode="HTML"
    )

@R.message(S.add_firebase)
async def owner_fb_add_done(msg: Message, state: FSMContext):
    d = load()
    if not is_owner(msg.from_user.id, d):
        await state.clear(); return
    text = msg.text.strip()
    if "|" in text:
        url, label = [x.strip() for x in text.split("|", 1)]
    else:
        url = text
        label = url.replace("https://", "").replace("http://", "").split(".")[0][:20]
    if not url.startswith("http"):
        await msg.answer(f"{em(EMOJI_CROSS, '❌')} URL http/https se start hona chahiye!", parse_mode="HTML")
        return
    fb_id = str(uuid.uuid4())[:8]
    d.setdefault("firebases", []).append({"id": fb_id, "url": url.rstrip("/"), "label": label})
    save(d)
    await state.clear()
    log_activity(d, "firebase_added", msg.from_user.id, f"{label} - {url}")
    await msg.answer(
        f"{em(EMOJI_CHECK, '✅')} <b>Firebase Added!</b>\n\n"
        f"{em(EMOJI_FIRE, '🔥')} Label: <b>{label}</b>\n"
        f"{em(EMOJI_STAR, '🔗')} URL: <code>{url}</code>\n\n"
        f"Scanner 60 second mein devices detect kar lega.",
        reply_markup=fb_menu_kb(load(), 0), parse_mode="HTML"
    )

@R.callback_query(F.data == "owner:fb:add_file")
async def owner_fb_add_file_start(cq: CallbackQuery, state: FSMContext):
    d = load()
    if not is_owner(cq.from_user.id, d):
        await cq.answer("🚫 Owner only!", show_alert=True)
        return
    await state.set_state(S.add_firebase_file)
    await cq.message.edit_text(
        f"{em(EMOJI_FIRE, '🔥')} <b>Add Firebase via TXT</b>\n\n"
        f"Ek .txt file bhejo jisme har line par ek URL ho:\n"
        f"<code>https://db1.firebaseio.com</code>\n"
        f"<code>https://db2.firebaseio.com</code>",
        reply_markup=kb([(f"{sc('cancel')}", "owner:fb:menu:0")]),
        parse_mode="HTML"
    )

@R.message(S.add_firebase_file)
async def owner_fb_add_file_done(msg: Message, state: FSMContext):
    d = load()
    if not is_owner(msg.from_user.id, d):
        await state.clear(); return
    content = None
    if msg.document:
        try:
            file = await msg.bot.get_file(msg.document.file_id)
            file_path = file.file_path
            downloaded = await msg.bot.download_file(file_path)
            content = downloaded.read().decode("utf-8", errors="ignore")
        except Exception as e:
            await msg.answer(f"{em(EMOJI_CROSS, '❌')} File download failed: {e}", parse_mode="HTML")
            return
    elif msg.text:
        content = msg.text
    if not content:
        await msg.answer(f"{em(EMOJI_CROSS, '❌')} Valid file ya text bhejo.", parse_mode="HTML")
        return
    urls = [line.strip() for line in content.splitlines() if line.strip() and line.strip().startswith("http")]
    if not urls:
        await msg.answer(f"{em(EMOJI_CROSS, '❌')} Koi valid URL nahi mila.", parse_mode="HTML")
        return
    added = 0
    for url in urls:
        label = url.replace("https://", "").replace("http://", "").split(".")[0][:20]
        fb_id = str(uuid.uuid4())[:8]
        d.setdefault("firebases", []).append({"id": fb_id, "url": url.rstrip("/"), "label": label})
        added += 1
    save(d)
    await state.clear()
    await msg.answer(
        f"{em(EMOJI_CHECK, '✅')} <b>{added} Firebase(s) Added!</b>",
        reply_markup=fb_menu_kb(load(), 0), parse_mode="HTML"
    )

@R.callback_query(F.data.startswith("owner:fb:del:"))
async def owner_fb_del(cq: CallbackQuery, state: FSMContext):
    d = load()
    if not is_owner(cq.from_user.id, d):
        await cq.answer("🚫 Owner only!", show_alert=True)
        return
    parts = cq.data.split(":")
    fb_id = parts[3]
    page = int(parts[4]) if len(parts) > 4 else 0
    fbs = d.get("firebases", [])
    d["firebases"] = [fb for fb in fbs if fb["id"] != fb_id]
    save(d)
    await cq.answer("🗑 Firebase Removed!")
    await cq.message.edit_text(
        f"{em(EMOJI_FIRE, '🔥')} <b>Firebase Manager</b>\n\nTotal DBs: <b>{len(d['firebases'])}</b>",
        reply_markup=fb_menu_kb(d, page), parse_mode="HTML"
    )

# ---------- OWNERS MENU ----------
@R.callback_query(F.data == "owner:owners:menu")
async def owner_owners_menu(cq: CallbackQuery, state: FSMContext):
    d = load()
    if not is_owner(cq.from_user.id, d):
        await cq.answer("🚫 Owner only!", show_alert=True)
        return
    await cq.message.edit_text(
        f"{em(EMOJI_CROWN, '👑')} <b>Super Admins Manager</b>\n\n"
        f"Total: <b>{len(d.get('owners', []))}</b>/6",
        reply_markup=owners_menu_kb(d), parse_mode="HTML"
    )

@R.callback_query(F.data == "owner:owners:add")
async def owner_owners_add_start(cq: CallbackQuery, state: FSMContext):
    d = load()
    if not is_owner(cq.from_user.id, d):
        await cq.answer("🚫 Owner only!", show_alert=True)
        return
    if len(d.get("owners", [])) >= 6:
        await cq.answer("❌ Max 6 super admins allowed!", show_alert=True)
        return
    await state.set_state(S.add_owner)
    await cq.message.edit_text(
        f"{em(EMOJI_CROWN, '👑')} <b>Add Super Admin</b>\n\n"
        f"User ka Telegram ID bhejo:\n<i>Example: 123456789</i>",
        reply_markup=kb([(f"{sc('cancel')}", "owner:owners:menu")]),
        parse_mode="HTML"
    )

@R.message(S.add_owner)
async def owner_owners_add_done(msg: Message, state: FSMContext):
    d = load()
    if not is_owner(msg.from_user.id, d):
        await state.clear(); return
    try:
        new_uid = int(msg.text.strip())
    except:
        await msg.answer(f"{em(EMOJI_CROSS, '❌')} Valid numeric ID bhejo:", parse_mode="HTML")
        return
    if new_uid in d.get("owners", []):
        await msg.answer(f"{em(EMOJI_WARNING, '⚠️')} Ye already super admin hai!", parse_mode="HTML")
        return
    d.setdefault("owners", []).append(new_uid)
    save(d)
    await state.clear()
    await msg.answer(
        f"{em(EMOJI_CHECK, '✅')} <b>Super Admin Added!</b>\n\nID: <code>{new_uid}</code>",
        reply_markup=owners_menu_kb(load()), parse_mode="HTML"
    )

@R.callback_query(F.data.startswith("owner:owners:del:"))
async def owner_owners_del(cq: CallbackQuery, state: FSMContext):
    d = load()
    if not is_owner(cq.from_user.id, d):
        await cq.answer("🚫 Owner only!", show_alert=True)
        return
    target = int(cq.data.split(":")[-1])
    if target == MAIN_OWNER:
        await cq.answer("❌ Main owner remove nahi ho sakta!", show_alert=True)
        return
    if target in d.get("owners", []):
        d["owners"].remove(target)
        save(d)
        await cq.answer("🗑 Removed!")
    await cq.message.edit_text(
        f"{em(EMOJI_CROWN, '👑')} <b>Super Admins Manager</b>\n\n"
        f"Total: <b>{len(d.get('owners', []))}</b>/6",
        reply_markup=owners_menu_kb(d), parse_mode="HTML"
    )

# ---------- ADMINS MENU ----------
@R.callback_query(F.data == "owner:admins:menu")
async def owner_admins_menu(cq: CallbackQuery, state: FSMContext):
    d = load()
    if not is_owner(cq.from_user.id, d):
        await cq.answer("🚫 Owner only!", show_alert=True)
        return
    await cq.message.edit_text(
        f"{em(EMOJI_SHIELD, '🛡')} <b>Admins Manager</b>\n\n"
        f"Total: <b>{len(d.get('admins', []))}</b>",
        reply_markup=admins_menu_kb(d), parse_mode="HTML"
    )

@R.callback_query(F.data == "owner:admins:add")
async def owner_admins_add_start(cq: CallbackQuery, state: FSMContext):
    d = load()
    if not is_owner(cq.from_user.id, d):
        await cq.answer("🚫 Owner only!", show_alert=True)
        return
    await state.set_state(S.add_admin)
    await cq.message.edit_text(
        f"{em(EMOJI_SHIELD, '🛡')} <b>Add Admin</b>\n\nUser ID bhejo:",
        reply_markup=kb([(f"{sc('cancel')}", "owner:admins:menu")]),
        parse_mode="HTML"
    )

@R.message(S.add_admin)
async def owner_admins_add_done(msg: Message, state: FSMContext):
    d = load()
    if not is_owner(msg.from_user.id, d):
        await state.clear(); return
    try:
        new_uid = int(msg.text.strip())
    except:
        await msg.answer(f"{em(EMOJI_CROSS, '❌')} Valid numeric ID bhejo:", parse_mode="HTML")
        return
    if new_uid in d.get("admins", []):
        await msg.answer(f"{em(EMOJI_WARNING, '⚠️')} Already admin!", parse_mode="HTML")
        return
    d.setdefault("admins", []).append(new_uid)
    save(d)
    await state.clear()
    await msg.answer(
        f"{em(EMOJI_CHECK, '✅')} <b>Admin Added!</b>\n\nID: <code>{new_uid}</code>",
        reply_markup=admins_menu_kb(load()), parse_mode="HTML"
    )

@R.callback_query(F.data.startswith("owner:admins:del:"))
async def owner_admins_del(cq: CallbackQuery, state: FSMContext):
    d = load()
    if not is_owner(cq.from_user.id, d):
        await cq.answer("🚫 Owner only!", show_alert=True)
        return
    target = int(cq.data.split(":")[-1])
    if target in d.get("admins", []):
        d["admins"].remove(target)
        save(d)
        await cq.answer("🗑 Removed!")
    await cq.message.edit_text(
        f"{em(EMOJI_SHIELD, '🛡')} <b>Admins Manager</b>\n\n"
        f"Total: <b>{len(d.get('admins', []))}</b>",
        reply_markup=admins_menu_kb(d), parse_mode="HTML"
    )

# ---------- USERS LIST ----------
@R.callback_query(F.data == "owner:users:list")
async def owner_users_list(cq: CallbackQuery, state: FSMContext):
    d = load()
    if not is_owner(cq.from_user.id, d):
        await cq.answer("🚫 Owner only!", show_alert=True)
        return
    text, markup = users_list_kb(d, "owner", 0)
    await cq.message.edit_text(text, reply_markup=markup, parse_mode="HTML")

@R.callback_query(F.data.startswith("owner:users:pg:"))
async def owner_users_pg(cq: CallbackQuery, state: FSMContext):
    d = load()
    if not is_owner(cq.from_user.id, d):
        await cq.answer("🚫 Owner only!", show_alert=True)
        return
    page = int(cq.data.split(":")[-1])
    text, markup = users_list_kb(d, "owner", page)
    await cq.message.edit_text(text, reply_markup=markup, parse_mode="HTML")

@R.callback_query(F.data == "admin:users:list")
async def admin_users_list(cq: CallbackQuery, state: FSMContext):
    d = load()
    if not is_admin(cq.from_user.id, d):
        await cq.answer("🚫 Admin only!", show_alert=True)
        return
    text, markup = users_list_kb(d, "admin", 0)
    await cq.message.edit_text(text, reply_markup=markup, parse_mode="HTML")

@R.callback_query(F.data.startswith("admin:users:pg:"))
async def admin_users_pg(cq: CallbackQuery, state: FSMContext):
    d = load()
    if not is_admin(cq.from_user.id, d):
        await cq.answer("🚫 Admin only!", show_alert=True)
        return
    page = int(cq.data.split(":")[-1])
    text, markup = users_list_kb(d, "admin", page)
    await cq.message.edit_text(text, reply_markup=markup, parse_mode="HTML")

# ---------- BAN / UNBAN ----------
@R.callback_query(F.data == "owner:ban")
async def owner_ban_start(cq: CallbackQuery, state: FSMContext):
    d = load()
    if not is_owner(cq.from_user.id, d):
        await cq.answer("🚫 Owner only!", show_alert=True)
        return
    await state.set_state(S.ban_user)
    await cq.message.edit_text(
        f"{em(EMOJI_CROSS, '🚫')} <b>Ban User</b>\n\nUser ID bhejo:",
        reply_markup=kb([(f"{sc('cancel')}", "owner:home")]),
        parse_mode="HTML"
    )

@R.message(S.ban_user)
async def owner_ban_done(msg: Message, state: FSMContext):
    d = load()
    if not is_owner(msg.from_user.id, d):
        await state.clear(); return
    try:
        target = int(msg.text.strip())
    except:
        await msg.answer(f"{em(EMOJI_CROSS, '❌')} Valid ID bhejo:", parse_mode="HTML")
        return
    if is_owner(target, d):
        await msg.answer(f"{em(EMOJI_CROSS, '❌')} Owner ko ban nahi kar sakte!", parse_mode="HTML")
        return
    if target not in d.get("banned", []):
        d.setdefault("banned", []).append(target)
        save(d)
    await state.clear()
    await msg.answer(
        f"{em(EMOJI_CHECK, '✅')} <b>User Banned!</b>\n\nID: <code>{target}</code>",
        reply_markup=kb([(f"{sc('back')}", "owner:home")]), parse_mode="HTML"
    )

@R.callback_query(F.data == "owner:unban:menu")
async def owner_unban_menu(cq: CallbackQuery, state: FSMContext):
    d = load()
    if not is_owner(cq.from_user.id, d):
        await cq.answer("🚫 Owner only!", show_alert=True)
        return
    banned = d.get("banned", [])
    if not banned:
        await cq.answer("✅ Koi banned user nahi!", show_alert=True)
        return
    await cq.message.edit_text(
        f"{em(EMOJI_CHECK, '✅')} <b>Unban User</b>\n\nSelect karo:",
        reply_markup=unban_menu_kb(d, "owner"), parse_mode="HTML"
    )

@R.callback_query(F.data.startswith("owner:unban:do:"))
async def owner_unban_do(cq: CallbackQuery, state: FSMContext):
    d = load()
    if not is_owner(cq.from_user.id, d):
        await cq.answer("🚫 Owner only!", show_alert=True)
        return
    target = int(cq.data.split(":")[-1])
    if target in d.get("banned", []):
        d["banned"].remove(target)
        save(d)
        await cq.answer("✅ Unbanned!")
    await cq.message.edit_text(
        f"{em(EMOJI_CHECK, '✅')} <b>Unban User</b>\n\nSelect karo:",
        reply_markup=unban_menu_kb(d, "owner"), parse_mode="HTML"
    )

@R.callback_query(F.data == "admin:ban")
async def admin_ban_start(cq: CallbackQuery, state: FSMContext):
    d = load()
    if not is_admin(cq.from_user.id, d):
        await cq.answer("🚫 Admin only!", show_alert=True)
        return
    await state.set_state(S.ban_user)
    await cq.message.edit_text(
        f"{em(EMOJI_CROSS, '🚫')} <b>Ban User</b>\n\nUser ID bhejo:",
        reply_markup=kb([(f"{sc('cancel')}", "admin:home")]),
        parse_mode="HTML"
    )

@R.callback_query(F.data == "admin:unban:menu")
async def admin_unban_menu(cq: CallbackQuery, state: FSMContext):
    d = load()
    if not is_admin(cq.from_user.id, d):
        await cq.answer("🚫 Admin only!", show_alert=True)
        return
    banned = d.get("banned", [])
    if not banned:
        await cq.answer("✅ Koi banned user nahi!", show_alert=True)
        return
    await cq.message.edit_text(
        f"{em(EMOJI_CHECK, '✅')} <b>Unban User</b>\n\nSelect:",
        reply_markup=unban_menu_kb(d, "admin"), parse_mode="HTML"
    )

@R.callback_query(F.data.startswith("admin:unban:do:"))
async def admin_unban_do(cq: CallbackQuery, state: FSMContext):
    d = load()
    if not is_admin(cq.from_user.id, d):
        await cq.answer("🚫 Admin only!", show_alert=True)
        return
    target = int(cq.data.split(":")[-1])
    if target in d.get("banned", []):
        d["banned"].remove(target)
        save(d)
        await cq.answer("✅ Unbanned!")
    await cq.message.edit_text(
        f"{em(EMOJI_CHECK, '✅')} <b>Unban User</b>\n\nSelect:",
        reply_markup=unban_menu_kb(d, "admin"), parse_mode="HTML"
    )

# ---------- BROADCAST ----------
@R.callback_query(F.data == "owner:broadcast")
async def owner_broadcast_start(cq: CallbackQuery, state: FSMContext):
    d = load()
    if not is_owner(cq.from_user.id, d):
        await cq.answer("🚫 Owner only!", show_alert=True)
        return
    await state.set_state(S.broadcast)
    await cq.message.edit_text(
        f"{em(EMOJI_BELL, '📢')} <b>Broadcast</b>\n\n"
        f"Jo message sabhi users ko bhejna hai woh type karo:",
        reply_markup=kb([(f"{sc('cancel')}", "owner:home")]),
        parse_mode="HTML"
    )

@R.message(S.broadcast)
async def owner_broadcast_done(msg: Message, state: FSMContext):
    d = load()
    if not is_owner(msg.from_user.id, d):
        await state.clear(); return
    broadcast_text = msg.text.strip()
    await state.clear()
    users = list(d.get("users", {}).keys())
    status_msg = await msg.answer(f"{em(EMOJI_BELL, '📢')} Broadcasting to <b>{len(users)}</b> users...", parse_mode="HTML")
    sent = 0
    failed = 0
    for uid_str in users:
        try:
            await msg.bot.send_message(int(uid_str), broadcast_text, parse_mode="HTML")
            sent += 1
            await asyncio.sleep(0.05)
        except Exception:
            failed += 1
    await status_msg.edit_text(
        f"{em(EMOJI_CHECK, '✅')} <b>Broadcast Complete!</b>\n\n"
        f"{em(EMOJI_CHECK, '📤')} Sent: <b>{sent}</b>\n"
        f"{em(EMOJI_CROSS, '❌')} Failed: <b>{failed}</b>",
        parse_mode="HTML"
    )

@R.callback_query(F.data == "admin:broadcast")
async def admin_broadcast_start(cq: CallbackQuery, state: FSMContext):
    d = load()
    if not is_admin(cq.from_user.id, d):
        await cq.answer("🚫 Admin only!", show_alert=True)
        return
    await state.set_state(S.broadcast)
    await cq.message.edit_text(
        f"{em(EMOJI_BELL, '📢')} <b>Broadcast</b>\n\nMessage type karo:",
        reply_markup=kb([(f"{sc('cancel')}", "admin:home")]),
        parse_mode="HTML"
    )

# ---------- STATS ----------
@R.callback_query(F.data == "owner:stats")
async def owner_stats(cq: CallbackQuery, state: FSMContext):
    d = load()
    if not is_owner(cq.from_user.id, d):
        await cq.answer("🚫 Owner only!", show_alert=True)
        return
    await cq.message.edit_text(
        api_stats_text(d),
        reply_markup=kb([(f"{sc('back')}", "owner:home")]),
        parse_mode="HTML"
    )

@R.callback_query(F.data == "admin:stats")
async def admin_stats(cq: CallbackQuery, state: FSMContext):
    d = load()
    if not is_admin(cq.from_user.id, d):
        await cq.answer("🚫 Admin only!", show_alert=True)
        return
    await cq.message.edit_text(
        api_stats_text(d),
        reply_markup=kb([(f"{sc('back')}", "admin:home")]),
        parse_mode="HTML"
    )

# ---------- ACTIVITY LOG ----------
@R.callback_query(F.data == "owner:activity")
async def owner_activity(cq: CallbackQuery, state: FSMContext):
    d = load()
    if not is_owner(cq.from_user.id, d):
        await cq.answer("🚫 Owner only!", show_alert=True)
        return
    logs = d.get("activity_log", [])[-20:]
    lines = [f"{em(EMOJI_GEAR, '📜')} <b>Recent Activity (last 20)</b>\n"]
    if not logs:
        lines.append(f"{em(EMOJI_WARNING, '😴')} No activity yet.")
    for entry in reversed(logs):
        ts = fmt_time(entry.get("timestamp", 0))
        lines.append(f"• <code>{ts}</code> — <b>{entry.get('action', '?')}</b> by <code>{entry.get('uid', '?')}</code>\n  <i>{entry.get('details', '')[:60]}</i>")
    await cq.message.edit_text(
        "\n".join(lines),
        reply_markup=kb([(f"{sc('back')}", "owner:home")]),
        parse_mode="HTML"
    )

# ---------- PRICING ----------
@R.callback_query(F.data == "owner:pricing:menu")
async def owner_pricing_menu(cq: CallbackQuery, state: FSMContext):
    d = load()
    if not is_owner(cq.from_user.id, d):
        await cq.answer("🚫 Owner only!", show_alert=True)
        return
    plans = d.get("pricing", {}).get("plans", [])
    lines = [f"{em(EMOJI_MONEY, '💳')} <b>Pricing Plans</b>\n\nTotal: <b>{len(plans)}</b>\n"]
    if not plans:
        lines.append(f"{em(EMOJI_WARNING, '😴')} No plans yet.")
    for i, p in enumerate(plans, 1):
        lines.append(f"{i}. <b>{p.get('name', '?')}</b> — ₹{p.get('price', 0)} → {p.get('credits', 0)} credits")
    rows = [[btn("ᴀᴅᴅ ᴘʟᴀɴ", "owner:pricing:add", EMOJI_CHECK, "➕", style="success")]]
    for i, p in enumerate(plans):
        rows.append([btn(f"🗑 {p.get('name', '?')}", f"owner:pricing:del:{i}", EMOJI_CROSS, "🗑", style="danger")])
    rows.append([btn("ʙᴀᴄᴋ", "owner:home", EMOJI_GEAR, "🔙", style="primary")])
    await cq.message.edit_text("\n".join(lines), reply_markup=InlineKeyboardMarkup(inline_keyboard=rows), parse_mode="HTML")

@R.callback_query(F.data == "owner:pricing:add")
async def owner_pricing_add(cq: CallbackQuery, state: FSMContext):
    d = load()
    if not is_owner(cq.from_user.id, d):
        await cq.answer("🚫 Owner only!", show_alert=True)
        return
    await state.set_state(S.add_plan_name)
    await cq.message.edit_text(
        f"{em(EMOJI_MONEY, '💳')} <b>Add Plan</b>\n\nPlan ka naam bhejo:",
        reply_markup=kb([(f"{sc('cancel')}", "owner:pricing:menu")]),
        parse_mode="HTML"
    )

@R.message(S.add_plan_name)
async def owner_pricing_name(msg: Message, state: FSMContext):
    await state.update_data(plan_name=msg.text.strip())
    await state.set_state(S.add_plan_price)
    await msg.answer(f"Price (₹) bhejo:", parse_mode="HTML")

@R.message(S.add_plan_price)
async def owner_pricing_price(msg: Message, state: FSMContext):
    try:
        price = int(msg.text.strip())
    except:
        await msg.answer(f"{em(EMOJI_CROSS, '❌')} Number bhejo:", parse_mode="HTML")
        return
    await state.update_data(plan_price=price)
    await state.set_state(S.add_plan_credits)
    await msg.answer(f"Credits bhejo:", parse_mode="HTML")

@R.message(S.add_plan_credits)
async def owner_pricing_credits(msg: Message, state: FSMContext):
    try:
        credits = int(msg.text.strip())
    except:
        await msg.answer(f"{em(EMOJI_CROSS, '❌')} Number bhejo:", parse_mode="HTML")
        return
    fsmd = await state.get_data()
    d = load()
    d.setdefault("pricing", {}).setdefault("plans", []).append({
        "name": fsmd.get("plan_name", "Plan"),
        "price": fsmd.get("plan_price", 0),
        "credits": credits
    })
    save(d)
    await state.clear()
    await msg.answer(
        f"{em(EMOJI_CHECK, '✅')} <b>Plan Added!</b>",
        reply_markup=kb([(f"{sc('back')}", "owner:pricing:menu")]),
        parse_mode="HTML"
    )

@R.callback_query(F.data.startswith("owner:pricing:del:"))
async def owner_pricing_del(cq: CallbackQuery, state: FSMContext):
    d = load()
    if not is_owner(cq.from_user.id, d):
        await cq.answer("🚫 Owner only!", show_alert=True)
        return
    idx = int(cq.data.split(":")[-1])
    plans = d.get("pricing", {}).get("plans", [])
    if 0 <= idx < len(plans):
        plans.pop(idx)
        save(d)
        await cq.answer("🗑 Removed!")
    await owner_pricing_menu(cq, state)

# ---------- REDEEM CODES ----------
@R.callback_query(F.data == "owner:redeem:menu")
async def owner_redeem_menu(cq: CallbackQuery, state: FSMContext):
    d = load()
    if not is_owner(cq.from_user.id, d):
        await cq.answer("🚫 Owner only!", show_alert=True)
        return
    codes = d.get("redeem_codes", {})
    lines = [f"{em(EMOJI_GIFT, '🎁')} <b>Redeem Codes</b>\n\nTotal: <b>{len(codes)}</b>\n"]
    for code, info in list(codes.items())[:10]:
        lines.append(f"• <code>{code}</code> → {info.get('credits', 0)} credits ({info.get('uses_left', 0)} left)")
    await cq.message.edit_text(
        "\n".join(lines),
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [btn("ɢᴇɴᴇʀᴀᴛᴇ ᴄᴏᴅᴇ", "owner:redeem:gen", EMOJI_CHECK, "➕", style="success")],
            [btn("ʙᴀᴄᴋ", "owner:home", EMOJI_GEAR, "🔙", style="primary")]
        ]), parse_mode="HTML"
    )

@R.callback_query(F.data == "owner:redeem:gen")
async def owner_redeem_gen_start(cq: CallbackQuery, state: FSMContext):
    d = load()
    if not is_owner(cq.from_user.id, d):
        await cq.answer("🚫 Owner only!", show_alert=True)
        return
    await state.set_state(S.gen_redeem_credits)
    await cq.message.edit_text(
        f"{em(EMOJI_GIFT, '🎁')} <b>Generate Redeem Code</b>\n\nCredits amount bhejo:",
        reply_markup=kb([(f"{sc('cancel')}", "owner:redeem:menu")]),
        parse_mode="HTML"
    )

@R.message(S.gen_redeem_credits)
async def owner_redeem_credits(msg: Message, state: FSMContext):
    try:
        credits = int(msg.text.strip())
    except:
        await msg.answer(f"{em(EMOJI_CROSS, '❌')} Number bhejo:", parse_mode="HTML")
        return
    await state.update_data(redeem_credits=credits)
    await state.set_state(S.gen_redeem_uses)
    await msg.answer(f"Kitne baar use ho sakta hai (uses)?", parse_mode="HTML")

@R.message(S.gen_redeem_uses)
async def owner_redeem_uses(msg: Message, state: FSMContext):
    try:
        uses = int(msg.text.strip())
    except:
        await msg.answer(f"{em(EMOJI_CROSS, '❌')} Number bhejo:", parse_mode="HTML")
        return
    fsmd = await state.get_data()
    code = "GIFT" + "".join(random.choices(string.ascii_uppercase + string.digits, k=8))
    d = load()
    d.setdefault("redeem_codes", {})[code] = {
        "credits": fsmd.get("redeem_credits", 0),
        "uses_left": uses,
        "created_by": msg.from_user.id,
        "created_at": int(time.time())
    }
    save(d)
    await state.clear()
    await msg.answer(
        f"{em(EMOJI_CHECK, '✅')} <b>Code Generated!</b>\n\n"
        f"{em(EMOJI_GIFT, '🎁')} Code: <code>{code}</code>\n"
        f"{em(EMOJI_MONEY, '💰')} Credits: <b>{fsmd.get('redeem_credits', 0)}</b>\n"
        f"{em(EMOJI_STAR, '🔢')} Uses: <b>{uses}</b>",
        reply_markup=kb([(f"{sc('back')}", "owner:redeem:menu")]),
        parse_mode="HTML"
    )

# ---------- CREDITS ADD / DEDUCT ----------
@R.callback_query(F.data == "owner:credits:add")
async def owner_credits_add_start(cq: CallbackQuery, state: FSMContext):
    d = load()
    if not is_owner(cq.from_user.id, d):
        await cq.answer("🚫 Owner only!", show_alert=True)
        return
    await state.set_state(S.add_credits_uid)
    await cq.message.edit_text(
        f"{em(EMOJI_MONEY, '💰')} <b>Add Credits</b>\n\nUser ID bhejo:",
        reply_markup=kb([(f"{sc('cancel')}", "owner:home")]),
        parse_mode="HTML"
    )

@R.message(S.add_credits_uid)
async def owner_credits_add_uid(msg: Message, state: FSMContext):
    try:
        target = int(msg.text.strip())
    except:
        await msg.answer(f"{em(EMOJI_CROSS, '❌')} Valid ID bhejo:", parse_mode="HTML")
        return
    await state.update_data(target_uid=target)
    await state.set_state(S.add_credits_amount)
    await msg.answer(f"Kitne credits add karne hain?", parse_mode="HTML")

@R.message(S.add_credits_amount)
async def owner_credits_add_amount(msg: Message, state: FSMContext):
    try:
        amount = int(msg.text.strip())
    except:
        await msg.answer(f"{em(EMOJI_CROSS, '❌')} Number bhejo:", parse_mode="HTML")
        return
    fsmd = await state.get_data()
    target = fsmd.get("target_uid")
    d = load()
    add_credits(target, amount, d, is_manual=True)
    save(d)
    await state.clear()
    await msg.answer(
        f"{em(EMOJI_CHECK, '✅')} <b>Credits Added!</b>\n\n"
        f"{em(EMOJI_STAR, '👤')} User: <code>{target}</code>\n"
        f"{em(EMOJI_MONEY, '💰')} +{amount} credits\n"
        f"{em(EMOJI_MONEY, '💳')} New balance: <b>{get_user_credits(target, d)}</b>",
        reply_markup=kb([(f"{sc('back')}", "owner:home")]),
        parse_mode="HTML"
    )

@R.callback_query(F.data == "owner:credits:deduct")
async def owner_credits_deduct_start(cq: CallbackQuery, state: FSMContext):
    d = load()
    if not is_owner(cq.from_user.id, d):
        await cq.answer("🚫 Owner only!", show_alert=True)
        return
    await state.set_state(S.deduct_credits_uid)
    await cq.message.edit_text(
        f"{em(EMOJI_CROSS, '💰')} <b>Deduct Credits</b>\n\nUser ID bhejo:",
        reply_markup=kb([(f"{sc('cancel')}", "owner:home")]),
        parse_mode="HTML"
    )

@R.message(S.deduct_credits_uid)
async def owner_credits_deduct_uid(msg: Message, state: FSMContext):
    try:
        target = int(msg.text.strip())
    except:
        await msg.answer(f"{em(EMOJI_CROSS, '❌')} Valid ID bhejo:", parse_mode="HTML")
        return
    await state.update_data(target_uid=target)
    await state.set_state(S.deduct_credits_amount)
    await msg.answer(f"Kitne credits deduct karne hain?", parse_mode="HTML")

@R.message(S.deduct_credits_amount)
async def owner_credits_deduct_amount(msg: Message, state: FSMContext):
    try:
        amount = int(msg.text.strip())
    except:
        await msg.answer(f"{em(EMOJI_CROSS, '❌')} Number bhejo:", parse_mode="HTML")
        return
    fsmd = await state.get_data()
    target = fsmd.get("target_uid")
    d = load()
    if deduct_credits(target, amount, d):
        save(d)
        await msg.answer(
            f"{em(EMOJI_CHECK, '✅')} <b>Credits Deducted!</b>\n\n"
            f"{em(EMOJI_STAR, '👤')} User: <code>{target}</code>\n"
            f"{em(EMOJI_MONEY, '💰')} -{amount} credits\n"
            f"{em(EMOJI_MONEY, '💳')} New balance: <b>{get_user_credits(target, d)}</b>",
            reply_markup=kb([(f"{sc('back')}", "owner:home")]),
            parse_mode="HTML"
        )
    else:
        await msg.answer(f"{em(EMOJI_CROSS, '❌')} User ke paas enough credits nahi!", parse_mode="HTML")
    await state.clear()

# ---------- ADD ALL / DEDUCT ALL ----------
@R.callback_query(F.data == "owner:add_all_credits")
async def owner_add_all_start(cq: CallbackQuery, state: FSMContext):
    d = load()
    if not is_owner(cq.from_user.id, d):
        await cq.answer("🚫 Owner only!", show_alert=True)
        return
    await state.set_state(S.add_all_credits_amount)
    await cq.message.edit_text(
        f"{em(EMOJI_MONEY, '💰')} <b>Add Credits to ALL Users</b>\n\n"
        f"Kitne credits sabhi users ko add karne hain?",
        reply_markup=kb([(f"{sc('cancel')}", "owner:home")]),
        parse_mode="HTML"
    )

@R.message(S.add_all_credits_amount)
async def owner_add_all_done(msg: Message, state: FSMContext):
    try:
        amount = int(msg.text.strip())
    except:
        await msg.answer(f"{em(EMOJI_CROSS, '❌')} Number bhejo:", parse_mode="HTML")
        return
    d = load()
    count = 0
    for uid_str in d.get("users", {}).keys():
        add_credits(int(uid_str), amount, d, is_manual=True)
        count += 1
    save(d)
    await state.clear()
    await msg.answer(
        f"{em(EMOJI_CHECK, '✅')} <b>Credits Added to ALL!</b>\n\n"
        f"{em(EMOJI_STAR, '👥')} Users: <b>{count}</b>\n"
        f"{em(EMOJI_MONEY, '💰')} +{amount} each",
        reply_markup=kb([(f"{sc('back')}", "owner:home")]),
        parse_mode="HTML"
    )

@R.callback_query(F.data == "owner:deduct_all_credits")
async def owner_deduct_all_start(cq: CallbackQuery, state: FSMContext):
    d = load()
    if not is_owner(cq.from_user.id, d):
        await cq.answer("🚫 Owner only!", show_alert=True)
        return
    await state.set_state(S.deduct_all_credits_amount)
    await cq.message.edit_text(
        f"{em(EMOJI_CROSS, '💰')} <b>Deduct Credits from ALL Users</b>\n\n"
        f"Kitne credits sabhi users se deduct karne hain?",
        reply_markup=kb([(f"{sc('cancel')}", "owner:home")]),
        parse_mode="HTML"
    )

@R.message(S.deduct_all_credits_amount)
async def owner_deduct_all_done(msg: Message, state: FSMContext):
    try:
        amount = int(msg.text.strip())
    except:
        await msg.answer(f"{em(EMOJI_CROSS, '❌')} Number bhejo:", parse_mode="HTML")
        return
    d = load()
    count = 0
    for uid_str in d.get("users", {}).keys():
        if deduct_credits(int(uid_str), amount, d):
            count += 1
    save(d)
    await state.clear()
    await msg.answer(
        f"{em(EMOJI_CHECK, '✅')} <b>Credits Deducted from ALL!</b>\n\n"
        f"{em(EMOJI_STAR, '👥')} Users affected: <b>{count}</b>\n"
        f"{em(EMOJI_MONEY, '💰')} -{amount} each",
        reply_markup=kb([(f"{sc('back')}", "owner:home")]),
        parse_mode="HTML"
    )

# ---------- FORCE JOIN ----------
@R.callback_query(F.data == "owner:fj:menu")
async def owner_fj_menu(cq: CallbackQuery, state: FSMContext):
    d = load()
    if not is_owner(cq.from_user.id, d):
        await cq.answer("🚫 Owner only!", show_alert=True)
        return
    fj = d.get("force_join", {})
    status = "🟢 ON" if fj.get("enabled") else "🔴 OFF"
    channels = fj.get("channels", [])
    lines = [f"{em(EMOJI_BELL, '📢')} <b>Force Join Manager</b>\n\nStatus: {status}\nChannels: <b>{len(channels)}</b>\n"]
    for ch in channels:
        lines.append(f"• {ch.get('title', '?')} — <code>{ch['id']}</code>")
    rows = [
        [btn("ᴛᴏɢɢʟᴇ ᴏɴ/ᴏғғ", "owner:fj:toggle", EMOJI_CHECK, "🔄", style="primary")],
        [btn("ᴀᴅᴅ ᴄʜᴀɴɴᴇʟ", "owner:fj:add", EMOJI_CHECK, "➕", style="success")]
    ]
    for i, ch in enumerate(channels):
        rows.append([btn(f"🗑 {ch.get('title', '?')}", f"owner:fj:del:{i}", EMOJI_CROSS, "🗑", style="danger")])
    rows.append([btn("ʙᴀᴄᴋ", "owner:home", EMOJI_GEAR, "🔙", style="primary")])
    await cq.message.edit_text("\n".join(lines), reply_markup=InlineKeyboardMarkup(inline_keyboard=rows), parse_mode="HTML")

@R.callback_query(F.data == "owner:fj:toggle")
async def owner_fj_toggle(cq: CallbackQuery, state: FSMContext):
    d = load()
    if not is_owner(cq.from_user.id, d):
        await cq.answer("🚫 Owner only!", show_alert=True)
        return
    fj = d.setdefault("force_join", {"enabled": False, "channels": []})
    fj["enabled"] = not fj.get("enabled", False)
    save(d)
    await cq.answer(f"Force Join {'ON' if fj['enabled'] else 'OFF'}!")
    await owner_fj_menu(cq, state)

@R.callback_query(F.data == "owner:fj:add")
async def owner_fj_add_start(cq: CallbackQuery, state: FSMContext):
    d = load()
    if not is_owner(cq.from_user.id, d):
        await cq.answer("🚫 Owner only!", show_alert=True)
        return
    await state.set_state(S.fj_add_channel)
    await cq.message.edit_text(
        f"{em(EMOJI_BELL, '📢')} <b>Add Force Join Channel</b>\n\n"
        f"Format: <code>channel_id | title | invite_link</code>\n"
        f"Example: <code>-1001234567890 | My Channel | https://t.me/mychannel</code>\n\n"
        f"Ya sirf channel ID aur link (title auto):",
        reply_markup=kb([(f"{sc('cancel')}", "owner:fj:menu")]),
        parse_mode="HTML"
    )

@R.message(S.fj_add_channel)
async def owner_fj_add_done(msg: Message, state: FSMContext):
    d = load()
    if not is_owner(msg.from_user.id, d):
        await state.clear(); return
    text = msg.text.strip()
    parts = [p.strip() for p in text.split("|")]
    if len(parts) >= 3:
        ch_id, title, link = parts[0], parts[1], parts[2]
    elif len(parts) == 2:
        ch_id, link = parts[0], parts[1]
        title = link.split("/")[-1] or "Channel"
    else:
        await msg.answer(f"{em(EMOJI_CROSS, '❌')} Format: channel_id | title | link", parse_mode="HTML")
        return
    fj = d.setdefault("force_join", {"enabled": False, "channels": []})
    fj.setdefault("channels", []).append({"id": ch_id, "title": title, "link": link, "required": True})
    save(d)
    await state.clear()
    await msg.answer(
        f"{em(EMOJI_CHECK, '✅')} <b>Channel Added!</b>",
        reply_markup=kb([(f"{sc('back')}", "owner:fj:menu")]),
        parse_mode="HTML"
    )

@R.callback_query(F.data.startswith("owner:fj:del:"))
async def owner_fj_del(cq: CallbackQuery, state: FSMContext):
    d = load()
    if not is_owner(cq.from_user.id, d):
        await cq.answer("🚫 Owner only!", show_alert=True)
        return
    idx = int(cq.data.split(":")[-1])
    fj = d.get("force_join", {})
    channels = fj.get("channels", [])
    if 0 <= idx < len(channels):
        channels.pop(idx)
        save(d)
        await cq.answer("🗑 Removed!")
    await owner_fj_menu(cq, state)

# ---------- SETTINGS ----------
@R.callback_query(F.data == "owner:settings")
async def owner_settings(cq: CallbackQuery, state: FSMContext):
    d = load()
    if not is_owner(cq.from_user.id, d):
        await cq.answer("🚫 Owner only!", show_alert=True)
        return
    ref_credits = d.get("settings", {}).get("ref_credits", 3)
    await cq.message.edit_text(
        f"{em(EMOJI_GEAR, '⚙️')} <b>Settings</b>\n\n"
        f"{em(EMOJI_GIFT, '🎁')} Referral Credits: <b>{ref_credits}</b>",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [btn("sᴇᴛ ʀᴇғ ᴄʀᴇᴅɪᴛs", "owner:set_ref", EMOJI_CHECK, "✏️", style="success")],
            [btn("ʙᴀᴄᴋ", "owner:home", EMOJI_GEAR, "🔙", style="primary")]
        ]), parse_mode="HTML"
    )

@R.callback_query(F.data == "owner:set_ref")
async def owner_set_ref_start(cq: CallbackQuery, state: FSMContext):
    d = load()
    if not is_owner(cq.from_user.id, d):
        await cq.answer("🚫 Owner only!", show_alert=True)
        return
    await state.set_state(S.set_ref_credits)
    await cq.message.edit_text(
        f"Referral credits amount bhejo:",
        reply_markup=kb([(f"{sc('cancel')}", "owner:settings")]),
        parse_mode="HTML"
    )

@R.message(S.set_ref_credits)
async def owner_set_ref_done(msg: Message, state: FSMContext):
    try:
        val = int(msg.text.strip())
    except:
        await msg.answer(f"{em(EMOJI_CROSS, '❌')} Number bhejo:", parse_mode="HTML")
        return
    d = load()
    d.setdefault("settings", {})["ref_credits"] = val
    save(d)
    await state.clear()
    await msg.answer(
        f"{em(EMOJI_CHECK, '✅')} <b>Updated!</b> Referral credits: <b>{val}</b>",
        reply_markup=kb([(f"{sc('back')}", "owner:settings")]),
        parse_mode="HTML"
    )

# ---------- SMS HISTORY ----------
@R.callback_query(F.data == "owner:sms_history")
async def owner_sms_history(cq: CallbackQuery, state: FSMContext):
    d = load()
    if not is_owner(cq.from_user.id, d):
        await cq.answer("🚫 Owner only!", show_alert=True)
        return
    history = d.get("sms_history", {})
    lines = [f"{em(EMOJI_STAR, '📋')} <b>SMS History (All Users)</b>\n"]
    total = 0
    for uid_str, entries in list(history.items())[:10]:
        for e in entries[-3:]:
            total += 1
            lines.append(f"• <code>{uid_str}</code> → {mask_number(e.get('number', '?'))} ({e.get('status', '?')})")
    if total == 0:
        lines.append(f"{em(EMOJI_WARNING, '😴')} No history.")
    await cq.message.edit_text(
        "\n".join(lines),
        reply_markup=kb([(f"{sc('back')}", "owner:home")]),
        parse_mode="HTML"
    )

@R.callback_query(F.data == "user:sms_history")
async def user_sms_history(cq: CallbackQuery, state: FSMContext):
    d = load()
    uid = cq.from_user.id
    history = d.get("sms_history", {}).get(str(uid), [])
    lines = [f"{em(EMOJI_STAR, '📜')} <b>My SMS History</b>\n"]
    if not history:
        lines.append(f"{em(EMOJI_WARNING, '😴')} No history yet.")
    for e in history[-20:]:
        ts = fmt_time(e.get("timestamp", 0))
        lines.append(f"• <code>{ts}</code> → {mask_number(e.get('number', '?'))} <b>{e.get('status', '?')}</b>")
    await cq.message.edit_text(
        "\n".join(lines),
        reply_markup=kb([(f"{sc('back')}", "user:home")]),
        parse_mode="HTML"
    )

# ---------- EXPORT SCRIPT ----------
@R.callback_query(F.data == "owner:export_script")
async def owner_export_script(cq: CallbackQuery, state: FSMContext):
    d = load()
    if not is_owner(cq.from_user.id, d):
        await cq.answer("🚫 Owner only!", show_alert=True)
        return
    export_data = {
        "exported_at": datetime.now().isoformat(),
        "version": _VERSION,
        "stats": d.get("stats", {}),
        "users_count": len(d.get("users", {})),
        "firebases": d.get("firebases", [])
    }
    text = json.dumps(export_data, indent=2)
    try:
        await cq.message.answer_document(
            document=FSInputFile(_DATA_FILE) if os.path.exists(_DATA_FILE) else None,
            caption=f"{em(EMOJI_GEAR, '📤')} <b>Script Export</b>\n\n<pre>{text[:3000]}</pre>",
            parse_mode="HTML"
        )
    except Exception:
        await cq.message.edit_text(
            f"{em(EMOJI_GEAR, '📤')} <b>Export Data:</b>\n\n<pre>{text[:3500]}</pre>",
            reply_markup=kb([(f"{sc('back')}", "owner:home")]),
            parse_mode="HTML"
        )

# ---------- TRACK NUMBER ----------
@R.callback_query(F.data == "owner:track")
async def owner_track_start(cq: CallbackQuery, state: FSMContext):
    d = load()
    if not is_owner(cq.from_user.id, d):
        await cq.answer("🚫 Owner only!", show_alert=True)
        return
    await state.set_state(S.track_number)
    await cq.message.edit_text(
        f"{em(EMOJI_STAR, '📊')} <b>Number Tracker</b>\n\nNumber enter karo:",
        reply_markup=kb([(f"{sc('cancel')}", "owner:home")]),
        parse_mode="HTML"
    )

@R.message(S.track_number)
async def owner_track_done(msg: Message, state: FSMContext):
    d = load()
    if not is_owner(msg.from_user.id, d):
        await state.clear(); return
    number = msg.text.strip()
    history = d.get("sms_history", {})
    found = []
    for uid_str, entries in history.items():
        for e in entries:
            if e.get("number") == number:
                found.append((uid_str, e))
    lines = [f"{em(EMOJI_STAR, '📊')} <b>Track: {mask_number(number)}</b>\n"]
    if not found:
        lines.append(f"{em(EMOJI_WARNING, '😴')} Koi record nahi mila.")
    for uid_str, e in found[-20:]:
        ts = fmt_time(e.get("timestamp", 0))
        lines.append(f"• <code>{ts}</code> — User <code>{uid_str}</code> → {e.get('status', '?')}")
    await state.clear()
    await msg.answer(
        "\n".join(lines),
        reply_markup=kb([(f"{sc('back')}", "owner:home")]),
        parse_mode="HTML"
    )

# ---------- USER CREDITS ----------
@R.callback_query(F.data == "user:credits")
async def user_credits(cq: CallbackQuery, state: FSMContext):
    d = load()
    uid = cq.from_user.id
    credits = get_user_credits(uid, d)
    await cq.message.edit_text(
        f"{em(EMOJI_MONEY, '💰')} <b>Your Credits</b>\n\n"
        f"{em(EMOJI_MONEY, '💳')} Balance: <b>{credits}</b>",
        reply_markup=kb([(f"{sc('back')}", "user:home")]),
        parse_mode="HTML"
    )

# ---------- USER REDEEM ----------
@R.callback_query(F.data == "user:redeem")
async def user_redeem_start(cq: CallbackQuery, state: FSMContext):
    await state.set_state(S.redeem_code)
    await cq.message.edit_text(
        f"{em(EMOJI_GIFT, '🎁')} <b>Redeem Code</b>\n\nCode enter karo:",
        reply_markup=kb([(f"{sc('cancel')}", "user:home")]),
        parse_mode="HTML"
    )

@R.message(S.redeem_code)
async def user_redeem_done(msg: Message, state: FSMContext):
    code = msg.text.strip().upper()
    d = load()
    uid = msg.from_user.id
    codes = d.get("redeem_codes", {})
    if code not in codes:
        await msg.answer(f"{em(EMOJI_CROSS, '❌')} Invalid code!", parse_mode="HTML")
        return
    info = codes[code]
    if info.get("uses_left", 0) <= 0:
        await msg.answer(f"{em(EMOJI_CROSS, '❌')} Code expired!", parse_mode="HTML")
        return
    credits = info.get("credits", 0)
    add_credits(uid, credits, d)
    info["uses_left"] -= 1
    if info["uses_left"] <= 0:
        del codes[code]
    save(d)
    await state.clear()
    await msg.answer(
        f"{em(EMOJI_GIFT, '🎉')} <b>Redeemed!</b>\n\n"
        f"{em(EMOJI_MONEY, '💰')} +{credits} credits added!",
        reply_markup=kb([(f"{sc('back')}", "user:home")]),
        parse_mode="HTML"
    )

# ---------- USER REFER ----------
@R.callback_query(F.data == "user:refer")
async def user_refer(cq: CallbackQuery, state: FSMContext):
    d = load()
    uid = cq.from_user.id
    code = generate_user_refer_code(uid, d)
    save(d)
    bot_username = (await cq.bot.get_me()).username
    link = f"https://t.me/{bot_username}?start={code}"
    ref_credits = d.get("settings", {}).get("ref_credits", 3)
    await cq.message.edit_text(
        f"{em(EMOJI_GIFT, '🎁')} <b>Refer & Earn</b>\n\n"
        f"{em(EMOJI_STAR, '🔗')} Your Code: <code>{code}</code>\n"
        f"{em(EMOJI_BELL, '📢')} Share Link: {link}\n\n"
        f"{em(EMOJI_MONEY, '💰')} Har referral par +{ref_credits} credits!",
        reply_markup=kb([(f"{sc('back')}", "user:home")]),
        parse_mode="HTML"
    )

# ---------- USER STATS ----------
@R.callback_query(F.data == "user:stats")
async def user_stats(cq: CallbackQuery, state: FSMContext):
    d = load()
    uid = cq.from_user.id
    udata = d.get("users", {}).get(str(uid), {})
    await cq.message.edit_text(
        f"{em(EMOJI_STAR, '📊')} <b>Your Stats</b>\n\n"
        f"{em(EMOJI_STAR, '👤')} Name: <b>{udata.get('name', '?')}</b>\n"
        f"{em(EMOJI_MONEY, '💰')} Credits: <b>{udata.get('credits', 0)}</b>\n"
        f"{em(EMOJI_CHECK, '📤')} Total SMS: <b>{udata.get('uses', 0)}</b>\n"
        f"{em(EMOJI_GIFT, '🎁')} Referral Code: <code>{udata.get('refer_code', 'N/A')}</code>",
        reply_markup=kb([(f"{sc('back')}", "user:home")]),
        parse_mode="HTML"
    )

# ---------- USER PRICING ----------
@R.callback_query(F.data == "user:pricing")
async def user_pricing(cq: CallbackQuery, state: FSMContext):
    d = load()
    plans = d.get("pricing", {}).get("plans", [])
    lines = [f"{em(EMOJI_MONEY, '💳')} <b>Pricing Plans</b>\n"]
    if not plans:
        lines.append(f"{em(EMOJI_WARNING, '😴')} Koi plan available nahi.")
    for i, p in enumerate(plans, 1):
        lines.append(f"{i}. <b>{p.get('name', '?')}</b> — ₹{p.get('price', 0)} → {p.get('credits', 0)} credits")
    lines.append(f"\n{em(EMOJI_BELL, '📢')} Buy karne ke liye owner se contact karein: {SUPER_ADMIN_NAME}")
    await cq.message.edit_text(
        "\n".join(lines),
        reply_markup=kb([(f"{sc('back')}", "user:home")]),
        parse_mode="HTML"
    )

# ---------- USER TRANSFER ----------
@R.callback_query(F.data == "user:transfer")
async def user_transfer_start(cq: CallbackQuery, state: FSMContext):
    await state.set_state(S.transfer_credits_uid)
    await cq.message.edit_text(
        f"{em(EMOJI_MONEY, '💸')} <b>Transfer Credits</b>\n\n"
        f"Receiver ka User ID bhejo:",
        reply_markup=kb([(f"{sc('cancel')}", "user:home")]),
        parse_mode="HTML"
    )

@R.message(S.transfer_credits_uid)
async def user_transfer_uid(msg: Message, state: FSMContext):
    try:
        target = int(msg.text.strip())
    except:
        await msg.answer(f"{em(EMOJI_CROSS, '❌')} Valid ID bhejo:", parse_mode="HTML")
        return
    if target == msg.from_user.id:
        await msg.answer(f"{em(EMOJI_CROSS, '❌')} Khud ko transfer nahi kar sakte!", parse_mode="HTML")
        return
    await state.update_data(target_uid=target)
    await state.set_state(S.transfer_credits_amount)
    await msg.answer(f"Kitne credits transfer karne hain?", parse_mode="HTML")

@R.message(S.transfer_credits_amount)
async def user_transfer_amount(msg: Message, state: FSMContext):
    try:
        amount = int(msg.text.strip())
    except:
        await msg.answer(f"{em(EMOJI_CROSS, '❌')} Number bhejo:", parse_mode="HTML")
        return
    fsmd = await state.get_data()
    target = fsmd.get("target_uid")
    d = load()
    uid = msg.from_user.id
    if deduct_credits(uid, amount, d):
        add_credits(target, amount, d)
        save(d)
        await msg.answer(
            f"{em(EMOJI_CHECK, '✅')} <b>Transferred!</b>\n\n"
            f"{em(EMOJI_STAR, '👤')} To: <code>{target}</code>\n"
            f"{em(EMOJI_MONEY, '💰')} Amount: <b>{amount}</b>",
            reply_markup=kb([(f"{sc('back')}", "user:home")]),
            parse_mode="HTML"
        )
    else:
        await msg.answer(f"{em(EMOJI_CROSS, '❌')} Enough credits nahi!", parse_mode="HTML")
    await state.clear()

# ---------- USER INFO ----------
@R.callback_query(F.data == "user:info")
async def user_info(cq: CallbackQuery, state: FSMContext):
    d = load()
    fbs = d.get("firebases", [])
    await cq.message.edit_text(
        f"{em(EMOJI_GEAR, 'ℹ️')} <b>Bot Info</b>\n\n"
        f"{em(EMOJI_ROCKET, '🚀')} Version: <b>{_VERSION}</b>\n"
        f"{em(EMOJI_CROWN, '👑')} Owner: {SUPER_ADMIN_NAME}\n"
        f"{em(EMOJI_FIRE, '🔥')} APIs: <b>{len(fbs)}</b>\n"
        f"{em(EMOJI_GEAR, '🔄')} Scanner: {get_scan_status()}",
        reply_markup=kb([(f"{sc('back')}", "user:home")]),
        parse_mode="HTML"
    )

# ---------- CONTACT DEVIL ----------
@R.callback_query(F.data == "user:contact_devil")
async def user_contact_devil(cq: CallbackQuery, state: FSMContext):
    await cq.answer("Contact owner!", show_alert=False)
    await cq.message.edit_text(
        f"{em(EMOJI_CROSS, '🔴')} <b>Contact Owner</b>\n\n"
        f"{em(EMOJI_CROWN, '👑')} {SUPER_ADMIN_NAME}\n"
        f"{em(EMOJI_STAR, '🔗')} {SUPER_ADMIN_LINK}",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [btn_url("ᴏᴘᴇɴ ᴏᴡɴᴇʀ", SUPER_ADMIN_LINK, EMOJI_CROWN, "👑", style="success")],
            [btn("ʙᴀᴄᴋ", "user:home", EMOJI_GEAR, "🔙", style="primary")]
        ]), parse_mode="HTML"
    )
