import asyncio
import http.server
import json
import os
import random
from threading import Thread
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import (
    ApplicationBuilder,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)


# Render port check fix
def run_dummy_server():
  port = int(os.environ.get("PORT", 10000))
  server = http.server.HTTPServer(
      ("0.0.0.0", port), http.server.SimpleHTTPRequestHandler
  )
  server.serve_forever()


server_thread = Thread(target=run_dummy_server)
server_thread.daemon = True
server_thread.start()

TOKEN = "9276362367:AAGKgFWBgVqG9Ar1tKYaNcCev78vQshIHKc"
UPI_ID = "gaurav735726.wallet@phonepe"
ACCOUNT_NAME = "gaurav"
ADMIN_IDS = [9282171193]
DEMO_CHANNEL_LINK = "https://t.me/+iaMXG6YFvoBkMzBl"
PROOF_CHANNEL_LINK = "https://t.me/+qjs5DQDf8l8xMzFl"
SUPPORT_LINK = "https://t.me/vault7425"
USERS_FILE = "users.json"
PLAN_STATS_FILE = "plan_stats.json"

PLANS = {
    "pack_1": {
        "name": "ciipiiii",
        "amount": "149",
        "videos": "20,000+ Private Videos",
        "badge": "💎",
        "link": "https://t.me/+ez6lNc-sbzljODhl",
    },
    "pack_2": {
        "name": "animal gurl s@x",
        "amount": "89",
        "videos": "10,000+ Private Videos",
        "badge": "▫️",
        "link": "https://t.me/+r15ub9VmfAJhYmQ1",
    },
    "pack_3": {
        "name": "insta premium le@ks",
        "amount": "79",
        "videos": "15,000+ Private Videos",
        "badge": "▫️",
        "link": "https://t.me/+r15ub9VmfAJhYmQ1",
    },
    "pack_4": {
        "name": "bro sister",
        "amount": "89",
        "videos": "8,000+ Private Videos",
        "badge": "▫️",
        "link": "https://t.me/+r15ub9VmfAJhYmQ1",
    },
    "pack_5": {
        "name": "r@p videeos",
        "amount": "129",
        "videos": "14,000+ Private Videos",
        "badge": "▫️",
        "link": "https://t.me/+Kv4sey-UjZ1jZTQ1",
    },
    "pack_6": {
        "name": "all in one pack",
        "amount": "179",
        "videos": "1 Lakh+ Private Videos",
        "badge": "🔥 Best Value",
        "link": "https://t.me/+7fhBzBeu4LE4NmY1",
    },
    "pack_7": {
        "name": "ultra vip pack",
        "amount": "249",
        "videos": "1 Lakh+ VIP Videos",
        "badge": "⚡ Popular",
        "link": "https://t.me/+7fhBzBeu4LE4NmY1",
    },
}

REJECT_REASONS = {
    "amt": {
        "label": "💸 Amount Mismatch",
        "user_msg": (
            "❌ Payment Verify Nahi Hui — Amount Mismatch\n\n"
            "Aapne jo amount pay kiya hai wo selected pack ki price se match"
            " nahi kar raha hai. Kripya sahi amount pay karke clear"
            " screenshot dobara bhejein ya Support par sampark karein."
        ),
    },
    "blur": {
        "label": "🖼 Blur / Fake SS",
        "user_msg": (
            "❌ Payment Verify Nahi Hui — Blur / Invalid Screenshot\n\n"
            "Aapka screenshot blur, cropped ya unclear/fake lag raha hai. Kripya"
            " UTR / Transaction ID ke saath poora aur saaf screenshot"
            " dobara bhejein."
        ),
    },
    "unpaid": {
        "label": "⏳ Payment Not Received",
        "user_msg": (
            "❌ Payment Verify Nahi Hui — Payment Not Received\n\n"
            "Abhi tak aapki payment hamare paas receive nahi hui hai. Agar aapne"
            " abhi payment ki hai toh thodi der baad screenshot bhejein ya"
            " Support par baat karein."
        ),
    },
    "direct": {
        "label": "🚫 Direct Reject",
        "user_msg": (
            "❌ Payment Verify Nahi Hui\n\n"
            "Aapki payment verify nahi ho payi hai. Kripya sahi payment karke"
            " clear screenshot dobara bhejein ya Support par sampark karein."
        ),
    },
}

DEFAULT_PLAN_KEY = "pack_6"

START_TEXT = (
    "✦ *VAULT ACCESS HUB*\n"
    "━━━━━━━━━━━━━━━━━━━━\n"
    "• One-time pass • Instant review\n"
    "• Entry starts at *₹79*\n"
    "━━━━━━━━━━━━━━━━━━━━\n"
    "Tap a pack below to preview:"
)


def load_users() -> set[int]:
  if not os.path.exists(USERS_FILE):
    return set()
  try:
    with open(USERS_FILE, "r", encoding="utf-8") as f:
      data = json.load(f)
      if isinstance(data, list):
        return {int(uid) for uid in data}
  except Exception as e:
    print(f"Error loading {USERS_FILE}: {e}")
  return set()


def save_users(users_set: set[int]) -> None:
  try:
    with open(USERS_FILE, "w", encoding="utf-8") as f:
      json.dump(sorted(users_set), f)
  except Exception as e:
    print(f"Error saving {USERS_FILE}: {e}")


TOTAL_USERS = load_users()


def register_user(user_id: int) -> None:
  if user_id not in TOTAL_USERS:
    TOTAL_USERS.add(user_id)
    save_users(TOTAL_USERS)


def _default_plan_stats() -> dict[str, dict[str, int]]:
  return {
      key: {"clicks": 0, "confirms": 0, "screenshots": 0}
      for key in PLANS
  }


def load_plan_stats() -> dict[str, dict[str, int]]:
  base = _default_plan_stats()
  if not os.path.exists(PLAN_STATS_FILE):
    return base
  try:
    with open(PLAN_STATS_FILE, "r", encoding="utf-8") as f:
      data = json.load(f)
      if isinstance(data, dict):
        for key, metrics in data.items():
          if key in base and isinstance(metrics, dict):
            base[key]["clicks"] = int(metrics.get("clicks", 0))
            base[key]["confirms"] = int(metrics.get("confirms", 0))
            base[key]["screenshots"] = int(metrics.get("screenshots", 0))
  except Exception as e:
    print(f"Error loading {PLAN_STATS_FILE}: {e}")
  return base


def save_plan_stats(stats_data: dict[str, dict[str, int]]) -> None:
  try:
    with open(PLAN_STATS_FILE, "w", encoding="utf-8") as f:
      json.dump(stats_data, f, indent=2)
  except Exception as e:
    print(f"Error saving {PLAN_STATS_FILE}: {e}")


PLAN_STATS = load_plan_stats()


def record_plan_event(plan_key: str, field: str) -> None:
  if plan_key not in PLAN_STATS:
    PLAN_STATS[plan_key] = {"clicks": 0, "confirms": 0, "screenshots": 0}
  if field in PLAN_STATS[plan_key]:
    PLAN_STATS[plan_key][field] += 1
    save_plan_stats(PLAN_STATS)


def _plan_button_label(plan_key: str) -> str:
  plan = PLANS[plan_key]
  badge = plan["badge"]
  if badge in ("💎", "▫️"):
    return f"{badge} {plan['name']} • ₹{plan['amount']}"
  return f"{plan['name']} • ₹{plan['amount']} ({badge})"


def build_main_keyboard() -> InlineKeyboardMarkup:
  return InlineKeyboardMarkup([
      [
          InlineKeyboardButton(
              _plan_button_label("pack_1"), callback_data="plan_pack_1"
          )
      ],
      [
          InlineKeyboardButton(
              _plan_button_label("pack_2"), callback_data="plan_pack_2"
          ),
          InlineKeyboardButton(
              _plan_button_label("pack_3"), callback_data="plan_pack_3"
          ),
      ],
      [
          InlineKeyboardButton(
              _plan_button_label("pack_4"), callback_data="plan_pack_4"
          ),
          InlineKeyboardButton(
              _plan_button_label("pack_5"), callback_data="plan_pack_5"
          ),
      ],
      [
          InlineKeyboardButton(
              _plan_button_label("pack_6"), callback_data="plan_pack_6"
          )
      ],
      [
          InlineKeyboardButton(
              _plan_button_label("pack_7"), callback_data="plan_pack_7"
          )
      ],
      [
          InlineKeyboardButton("📸 Proofs", url=PROOF_CHANNEL_LINK),
          InlineKeyboardButton("🎬 Demo", url=DEMO_CHANNEL_LINK),
      ],
      [InlineKeyboardButton("💬 Support (@vault7425)", url=SUPPORT_LINK)],
  ])


def build_reject_reasons_keyboard(
    target_user_id: int, plan_key: str
) -> InlineKeyboardMarkup:
  return InlineKeyboardMarkup([
      [
          InlineKeyboardButton(
              REJECT_REASONS["amt"]["label"],
              callback_data=f"rejreason|{target_user_id}|{plan_key}|amt",
          ),
          InlineKeyboardButton(
              REJECT_REASONS["blur"]["label"],
              callback_data=f"rejreason|{target_user_id}|{plan_key}|blur",
          ),
      ],
      [
          InlineKeyboardButton(
              REJECT_REASONS["unpaid"]["label"],
              callback_data=f"rejreason|{target_user_id}|{plan_key}|unpaid",
          ),
          InlineKeyboardButton(
              REJECT_REASONS["direct"]["label"],
              callback_data=f"rejreason|{target_user_id}|{plan_key}|direct",
          ),
      ],
  ])


def get_qr_file_path():
  for candidate in (
      "qr.JPG",
      "qr.jpg",
      "qr.jpeg",
      "qr.JPEG",
      "qr.png",
      "qr.PNG",
  ):
    if os.path.isfile(candidate):
      return candidate
  return None


async def safe_delete_message(
    context: ContextTypes.DEFAULT_TYPE, chat_id: int, message_id: int | None
):
  if not message_id:
    return
  try:
    await context.bot.delete_message(chat_id=chat_id, message_id=message_id)
  except Exception:
    pass


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
  if not update.message or not update.effective_user:
    return
  register_user(update.effective_user.id)
  if context.user_data is not None:
    prev_qr_msg = context.user_data.pop("last_qr_message_id", None)
    chat_id = update.effective_chat.id if update.effective_chat else None
    if chat_id:
      await safe_delete_message(context, chat_id, prev_qr_msg)
    context.user_data["waiting_for_screenshot"] = False

  await update.message.reply_text(
      START_TEXT, reply_markup=build_main_keyboard(), parse_mode="Markdown"
  )


async def button_click(update: Update, context: ContextTypes.DEFAULT_TYPE):
  query = update.callback_query
  if not query or not query.message:
    return
  await query.answer()
  data = query.data or ""
  chat_id = query.message.chat_id
  msg_id = query.message.message_id

  if data == "main_menu":
    if context.user_data is not None:
      prev_qr_msg = context.user_data.pop("last_qr_message_id", None)
      if prev_qr_msg and prev_qr_msg != msg_id:
        await safe_delete_message(context, chat_id, prev_qr_msg)
      context.user_data["waiting_for_screenshot"] = False

    if query.message.photo:
      await safe_delete_message(context, chat_id, msg_id)
      await context.bot.send_message(
          chat_id=chat_id,
          text=START_TEXT,
          reply_markup=build_main_keyboard(),
          parse_mode="Markdown",
      )
      return

    try:
      await query.edit_message_text(
          START_TEXT,
          reply_markup=build_main_keyboard(),
          parse_mode="Markdown",
      )
    except Exception:
      await context.bot.send_message(
          chat_id=chat_id,
          text=START_TEXT,
          reply_markup=build_main_keyboard(),
          parse_mode="Markdown",
      )
    return

  if data.startswith("approve|") or data.startswith("approve_"):
    payload = (
        data.replace("approve|", "", 1)
        if data.startswith("approve|")
        else data.replace("approve_", "", 1)
    )
    sep = "|" if "|" in payload else "_"
    parts = payload.split(sep, 1)
    try:
      target_user_id = int(parts[0])
    except ValueError:
      return

    plan_key = (
        parts[1] if len(parts) > 1 and parts[1] in PLANS else DEFAULT_PLAN_KEY
    )
    plan = PLANS[plan_key]
    access_link = plan["link"].strip()

    try:
      if access_link:
        cover_keyboard = InlineKeyboardMarkup(
            [[InlineKeyboardButton("🔓 Open Group Access", url=access_link)]]
        )
        await context.bot.send_message(
            chat_id=target_user_id,
            text=(
                "✦ *ACCESS APPROVED*\n"
                "━━━━━━━━━━━━━━━━━━━━\n"
                f"Pack: *{plan['name']}*\n"
                "Status: Verified\n\n"
                "Tap below to join your group."
            ),
            reply_markup=cover_keyboard,
            parse_mode="Markdown",
        )
      else:
        await context.bot.send_message(
            chat_id=target_user_id,
            text=(
                "✦ *ACCESS APPROVED*\n"
                "━━━━━━━━━━━━━━━━━━━━\n"
                f"Pack: *{plan['name']}*\n"
                f"Contact support: {SUPPORT_LINK}"
            ),
            parse_mode="Markdown",
        )
    except Exception as e:
      print(f"Error sending approval message to user {target_user_id}: {e}")

    try:
      base_text = query.message.text or query.message.caption or ""
      updated = f"{base_text}\n\n✅ APPROVED • {plan['name']}"
      if query.message.text:
        await query.edit_message_text(text=updated, reply_markup=None)
      else:
        await query.edit_message_caption(caption=updated, reply_markup=None)
    except Exception:
      pass
    return

  if data.startswith("reject|") or data.startswith("reject_"):
    payload = (
        data.replace("reject|", "", 1)
        if data.startswith("reject|")
        else data.replace("reject_", "", 1)
    )
    sep = "|" if "|" in payload else "_"
    parts = payload.split(sep, 1)
    try:
      target_user_id = int(parts[0])
    except ValueError:
      return

    plan_key = (
        parts[1] if len(parts) > 1 and parts[1] in PLANS else DEFAULT_PLAN_KEY
    )
    reasons_kb = build_reject_reasons_keyboard(target_user_id, plan_key)
    try:
      if query.message.text:
        await query.edit_message_text(
            text=(query.message.text or "") + "\n\nSelect rejection reason:",
            reply_markup=reasons_kb,
        )
      else:
        await query.edit_message_caption(
            caption=(query.message.caption or "")
            + "\n\nSelect rejection reason:",
            reply_markup=reasons_kb,
        )
    except Exception as e:
      print(f"Error showing reject reasons: {e}")
    return

  if data.startswith("rejreason|"):
    payload = data.replace("rejreason|", "", 1)
    parts = payload.split("|")
    if len(parts) < 3:
      return
    try:
      target_user_id = int(parts[0])
    except ValueError:
      return

    plan_key = parts[1] if parts[1] in PLANS else DEFAULT_PLAN_KEY
    reason_code = parts[2] if parts[2] in REJECT_REASONS else "direct"
    reason_info = REJECT_REASONS[reason_code]
    plan_name = PLANS[plan_key]["name"]

    user_text = f"Pack: {plan_name}\n\n{reason_info['user_msg']}"
    try:
      await context.bot.send_message(
          chat_id=target_user_id,
          text=user_text,
      )
    except Exception as e:
      print(f"Error sending reject message to user {target_user_id}: {e}")

    try:
      base_text = (query.message.text or query.message.caption or "").replace(
          "\n\nSelect rejection reason:", ""
      )
      updated = (
          f"{base_text}\n\n❌ REJECTED ({reason_info['label']}) • {plan_name}"
      )
      if query.message.text:
        await query.edit_message_text(text=updated, reply_markup=None)
      else:
        await query.edit_message_caption(caption=updated, reply_markup=None)
    except Exception as e:
      print(f"Error updating admin reject status: {e}")
    return

  if data.startswith("plan_"):
    plan_key = data.replace("plan_", "", 1)
    plan = PLANS.get(plan_key)
    if not plan:
      return

    record_plan_event(plan_key, "clicks")

    if context.user_data is not None:
      prev_qr_msg = context.user_data.pop("last_qr_message_id", None)
      if prev_qr_msg and prev_qr_msg != msg_id:
        await safe_delete_message(context, chat_id, prev_qr_msg)

    text = (
        "✦ *PACK PREVIEW*\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        f"• Pack: *{plan['name']}*\n"
        f"• Price: *₹{plan['amount']}*\n"
        f"• Scope: {plan['videos']}\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        "Proceed to generate your payment pass."
    )

    keyboard = InlineKeyboardMarkup([
        [
            InlineKeyboardButton(
                "✅ Proceed", callback_data=f"confirm_{plan_key}"
            ),
            InlineKeyboardButton("🔙 Menu", callback_data="main_menu"),
        ]
    ])

    if query.message.photo:
      await safe_delete_message(context, chat_id, msg_id)
      await context.bot.send_message(
          chat_id=chat_id,
          text=text,
          reply_markup=keyboard,
          parse_mode="Markdown",
      )
      return

    try:
      await query.edit_message_text(
          text, reply_markup=keyboard, parse_mode="Markdown"
      )
    except Exception:
      await context.bot.send_message(
          chat_id=chat_id,
          text=text,
          reply_markup=keyboard,
          parse_mode="Markdown",
      )

  elif data.startswith("confirm_"):
    plan_key = data.replace("confirm_", "", 1)
    plan = PLANS.get(plan_key)
    if not plan:
      return

    record_plan_event(plan_key, "confirms")

    txn_id = f"TXN-{random.randint(100000, 999999)}"
    if context.user_data is not None:
      prev_qr_msg = context.user_data.pop("last_qr_message_id", None)
      if prev_qr_msg and prev_qr_msg != msg_id:
        await safe_delete_message(context, chat_id, prev_qr_msg)
      context.user_data["current_plan_key"] = plan_key
      context.user_data["current_plan"] = plan["name"]
      context.user_data["current_amount"] = plan["amount"]
      context.user_data["txn_id"] = txn_id

    await safe_delete_message(context, chat_id, msg_id)

    upi_line = (
        f"• UPI: `{UPI_ID}` ✅\n"
        if UPI_ID.strip()
        else "• Pay Mode: Scan QR below\n"
    )
    caption = (
        "🧾 *PAYMENT PASS*\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        f"• Pack: *{plan['name']}*\n"
        f"• Amount: *₹{plan['amount']}*\n"
        f"• Ref: `{txn_id}`\n"
        f"{upi_line}"
        f"• Holder: `{ACCOUNT_NAME}`\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        "Scan QR, pay exact amount, then tap *Upload SS*."
    )

    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("📸 Upload SS", callback_data="send_ss")],
        [InlineKeyboardButton("🔙 Back", callback_data=f"plan_{plan_key}")],
    ])

    qr_path = get_qr_file_path()
    sent_msg = None
    if qr_path:
      try:
        with open(qr_path, "rb") as qr_file:
          sent_msg = await context.bot.send_photo(
              chat_id=chat_id,
              photo=qr_file,
              caption=caption,
              reply_markup=keyboard,
              parse_mode="Markdown",
          )
      except Exception as e:
        print(f"Error sending QR photo ({qr_path}): {e}")

    if not sent_msg:
      try:
        sent_msg = await context.bot.send_message(
            chat_id=chat_id,
            text=caption,
            reply_markup=keyboard,
            parse_mode="Markdown",
        )
      except Exception:
        sent_msg = await context.bot.send_message(
            chat_id=chat_id,
            text=caption.replace("*", "").replace("`", ""),
            reply_markup=keyboard,
        )

    if sent_msg and context.user_data is not None:
      context.user_data["last_qr_message_id"] = sent_msg.message_id

  elif data == "send_ss":
    user_data = context.user_data if context.user_data is not None else {}
    txn_id = user_data.get("txn_id", "N/A")
    amount = user_data.get("current_amount", "N/A")
    prev_qr_msg = user_data.pop("last_qr_message_id", None)

    if prev_qr_msg and prev_qr_msg != msg_id:
      await safe_delete_message(context, chat_id, prev_qr_msg)
    await safe_delete_message(context, chat_id, msg_id)

    text = (
        "📸 *SCREENSHOT DROP*\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        f"• Ref: `{txn_id}`\n"
        f"• Amount: *₹{amount}*\n"
        "━━━━━━━━━━━━━━━━━━━━\n"
        "Send a clear photo here.\n"
        "Use `/cancel` to abort."
    )
    try:
      await context.bot.send_message(
          chat_id=chat_id, text=text, parse_mode="Markdown"
      )
    except Exception:
      await context.bot.send_message(
          chat_id=chat_id, text=text.replace("*", "").replace("`", "")
      )
    if context.user_data is not None:
      context.user_data["waiting_for_screenshot"] = True


async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
  if not update.message or not update.effective_user:
    return
  if update.effective_user.id in ADMIN_IDS:
    lines = [
        "📊 *Vault Telemetry*\n",
        f"👤 Unique Users: `{len(TOTAL_USERS)}`\n",
        "🔥 *Plan Metrics (Clicks | Confirms | SS):*",
    ]
    for key, plan in PLANS.items():
      s = PLAN_STATS.get(key, {"clicks": 0, "confirms": 0, "screenshots": 0})
      lines.append(
          f"• {plan['name']} (₹{plan['amount']}): "
          f"`{s['clicks']}` | `{s['confirms']}` | `{s['screenshots']}`"
      )
    await update.message.reply_text("\n".join(lines), parse_mode="Markdown")
  else:
    await update.message.reply_text("You are not authorized to use this command.")


async def send_broadcast_to_users(
    context: ContextTypes.DEFAULT_TYPE,
    text_msg: str | None,
    photo_file_id: str | None = None,
) -> dict[str, int]:
  sent_count = 0
  failed_count = 0
  for uid in list(TOTAL_USERS):
    try:
      if photo_file_id:
        await context.bot.send_photo(
            chat_id=uid,
            photo=photo_file_id,
            caption=text_msg or None,
        )
      elif text_msg:
        await context.bot.send_message(chat_id=uid, text=text_msg)
      sent_count += 1
    except Exception:
      failed_count += 1
  return {
      "sent": sent_count,
      "failed": failed_count,
      "total": sent_count + failed_count,
  }


def format_broadcast_report(kind: str, result: dict[str, int]) -> str:
  return (
      f"✅ *{kind} Broadcast Report*\n\n"
      f"📤 Delivered: `{result['sent']}`\n"
      f"⚠️ Failed / Blocked: `{result['failed']}`\n"
      f"👥 Targeted Users: `{result['total']}`"
  )


def extract_broadcast_text_from_caption(caption: str | None) -> str | None:
  if not caption:
    return None
  stripped = caption.strip()
  if stripped.startswith("/broadcast"):
    after_cmd = stripped[len("/broadcast") :].strip()
    if after_cmd.startswith("@"):
      parts = after_cmd.split(" ", 1)
      after_cmd = parts[1].strip() if len(parts) > 1 else ""
    return after_cmd or None
  return None


async def broadcast(update: Update, context: ContextTypes.DEFAULT_TYPE):
  if not update.message or not update.effective_user:
    return
  if update.effective_user.id not in ADMIN_IDS:
    await update.message.reply_text("You are not authorized to broadcast.")
    return

  if update.message.photo:
    caption_text = extract_broadcast_text_from_caption(update.message.caption)
    photo_file_id = update.message.photo[-1].file_id
    result = await send_broadcast_to_users(
        context, text_msg=caption_text, photo_file_id=photo_file_id
    )
    await update.message.reply_text(
        format_broadcast_report("Photo", result), parse_mode="Markdown"
    )
    return

  message_text = " ".join(context.args or []).strip()
  if not message_text:
    await update.message.reply_text(
        "Use `/broadcast Hello everyone!` or send a photo with caption"
        " `/broadcast Your text`.",
        parse_mode="Markdown",
    )
    return

  result = await send_broadcast_to_users(context, text_msg=message_text)
  await update.message.reply_text(
      format_broadcast_report("Text", result), parse_mode="Markdown"
  )


async def handle_photo_message(
    update: Update, context: ContextTypes.DEFAULT_TYPE
):
  if not update.message or not update.effective_user or not update.message.photo:
    return
  register_user(update.effective_user.id)

  if (
      update.effective_user.id in ADMIN_IDS
      and (update.message.caption or "").strip().startswith("/broadcast")
  ):
    caption_text = extract_broadcast_text_from_caption(update.message.caption)
    photo_file_id = update.message.photo[-1].file_id
    result = await send_broadcast_to_users(
        context, text_msg=caption_text, photo_file_id=photo_file_id
    )
    await update.message.reply_text(
        format_broadcast_report("Photo", result), parse_mode="Markdown"
    )
    return

  user_data = context.user_data if context.user_data is not None else {}
  if not user_data.get("waiting_for_screenshot"):
    return

  user = update.effective_user
  plan_key = user_data.get("current_plan_key", DEFAULT_PLAN_KEY)
  if plan_key not in PLANS:
    plan_key = DEFAULT_PLAN_KEY
  plan = PLANS[plan_key]

  record_plan_event(plan_key, "screenshots")

  txn_id = user_data.get("txn_id", "N/A")
  plan_name = user_data.get("current_plan", plan["name"])
  amount = user_data.get("current_amount", plan["amount"])
  photo_file_id = update.message.photo[-1].file_id

  admin_caption = (
      "🧾 PAYMENT SUBMISSION\n"
      "--------------------\n"
      f"User: {user.full_name} (@{user.username or 'None'})\n"
      f"ID: {user.id}\n"
      f"Pack: {plan_name}\n"
      f"Amount: Rs.{amount}\n"
      f"Ref: {txn_id}"
  )

  keyboard = InlineKeyboardMarkup([
      [
          InlineKeyboardButton(
              "✅ Approve", callback_data=f"approve|{user.id}|{plan_key}"
          ),
          InlineKeyboardButton(
              "❌ Reject", callback_data=f"reject|{user.id}|{plan_key}"
          ),
      ]
  ])

  delivered_count = 0
  for admin_id in ADMIN_IDS:
    sent_to_admin = False
    try:
      await context.bot.send_photo(
          chat_id=admin_id,
          photo=photo_file_id,
          caption=admin_caption,
          reply_markup=keyboard,
      )
      sent_to_admin = True
    except Exception as e:
      print(f"send_photo error for admin {admin_id}: {e}")
      try:
        await context.bot.send_photo(chat_id=admin_id, photo=photo_file_id)
        await context.bot.send_message(
            chat_id=admin_id,
            text=admin_caption,
            reply_markup=keyboard,
        )
        sent_to_admin = True
      except Exception as fallback_err:
        print(f"Fallback send error for admin {admin_id}: {fallback_err}")

    if sent_to_admin:
      delivered_count += 1

  if delivered_count > 0:
    await update.message.reply_text(
        "✅ *Queued for Review*\n\n"
        "Screenshot admin ko bhej diya gaya hai. Approve hote hi link mil"
        " jayega.",
        parse_mode="Markdown",
    )
    if context.user_data is not None:
      context.user_data["waiting_for_screenshot"] = False
  else:
    await update.message.reply_text(
        "⚠️ *Delivery Issue*\n\n"
        "Abhi screenshot admin tak nahi pahunch paya. Kripya thodi der baad"
        " dobara bhejein ya Support par sampark karein.",
        parse_mode="Markdown",
    )


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
  if not update.message:
    return
  if context.user_data is not None:
    prev_qr_msg = context.user_data.pop("last_qr_message_id", None)
    chat_id = update.effective_chat.id if update.effective_chat else None
    if chat_id:
      await safe_delete_message(context, chat_id, prev_qr_msg)
    context.user_data["waiting_for_screenshot"] = False
  await update.message.reply_text("Cancelled. Use /start to open menu.")


async def main():
  application = ApplicationBuilder().token(TOKEN).build()
  application.add_handler(CommandHandler("start", start))
  application.add_handler(CommandHandler("stats", stats))
  application.add_handler(CommandHandler("broadcast", broadcast))
  application.add_handler(CommandHandler("cancel", cancel))
  application.add_handler(CallbackQueryHandler(button_click))
  application.add_handler(
      MessageHandler(filters.PHOTO & ~filters.COMMAND, handle_photo_message)
  )
  print(f"Bot is running cleanly... ACTIVE ADMIN_IDS={ADMIN_IDS}")
  async with application:
    await application.initialize()
    await application.start()
    await application.updater.start_polling(drop_pending_updates=True)
    try:
      while True:
        await asyncio.sleep(3600)
    finally:
      await application.updater.stop()
      await application.stop()
      await application.shutdown()


if __name__ == "__main__":
  try:
    asyncio.run(main())
  except KeyboardInterrupt:
    pass
