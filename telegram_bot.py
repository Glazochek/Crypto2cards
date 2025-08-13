from aiogram import types, F
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove, InlineKeyboardMarkup, \
    InlineKeyboardButton, WebAppInfo, CallbackQuery
from aiogram.utils.formatting import Text
from vars import *
from web_functions.other import get_now


class Registration(StatesGroup):
    full_name = State()
    country = State()
    address = State()
    phone_number = State()
    email = State()
    confirm = State()


greeting_txt = f"""
<b>Welcome to Crypto2Cards!</b>

💳 Here, you can create cryptocards and top up them with crypto completely anonymously  

🛠️ Support: @glazxchek
"""


@dp.message(Command("start"))
async def greeting_message(message: types.Message, state):
    await state.clear()
    if db.get("Users", chat_id=message.chat.id):
        webapp_button = InlineKeyboardButton(text="Open app", web_app=WebAppInfo(url=WEBSITE_URL))
        reply_markup = InlineKeyboardMarkup(inline_keyboard=[[webapp_button]])
        await message.answer("🚀", reply_markup=ReplyKeyboardRemove())
        await message.answer(greeting_txt + "\n/edit_profile - to edit profile information", reply_markup=reply_markup)
    else:
        await message.answer(greeting_txt,
                             reply_markup=ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text="Start registration")]],
                                                              resize_keyboard=True, is_persistent=True))


@dp.message(F.text == "Start registration")
@dp.message(F.text == "/edit_profile")
async def start_registration(message, state: FSMContext):
    await message.answer("Please enter your full name:",
                         reply_markup=ReplyKeyboardMarkup(keyboard=[[KeyboardButton(
                             text=f"{message.from_user.first_name} {message.from_user.last_name or ''}")]],
                                                          resize_keyboard=True, is_persistent=True))
    await state.set_state(Registration.full_name)



@dp.message(Registration.full_name)
async def get_full_name(message: types.Message, state):
    await state.update_data(full_name=message.text)
    await message.answer("Please share your country:",
                         reply_markup=ReplyKeyboardRemove())
    await state.set_state(Registration.country)



@dp.message(Registration.country)
async def get_country(message: types.Message, state):
    await state.update_data(country=message.text)
    await message.answer("Please share your address:",
                         reply_markup=ReplyKeyboardRemove())
    await state.set_state(Registration.address)



@dp.message(Registration.address)
async def get_address(message: types.Message, state):
    if message.text:
        await state.update_data(address=message.text)
        await message.answer("Please share your phone number:",
                             reply_markup=ReplyKeyboardMarkup(
                                 keyboard=[[KeyboardButton(text="Share Contact", request_contact=True)]],
                                 resize_keyboard=True, is_persistent=True))
        await state.set_state(Registration.phone_number)
    else:
        await message.answer("Please share a valid location.")


@dp.message(Registration.phone_number)
async def get_phone_number(message: types.Message, state):
    if message.contact or (message.text and "+" in message.text):
        if message.contact:
            await state.update_data(phone_number=message.contact.phone_number)
        else:
            await state.update_data(phone_number=message.text)

        await message.answer("Please enter your email or skip:",
                             reply_markup=ReplyKeyboardMarkup(
                                 resize_keyboard=True,
                                 keyboard=[[KeyboardButton(text="Skip")]],
                                 s_persistent=True
                             ))
        await state.set_state(Registration.email)
    else:
        await message.answer("Please share a valid phone number! Use + if you write phone manually")


@dp.message(Registration.email)
async def get_email(message: types.Message, state):
    if message.text == "Skip":
        await state.update_data(email="Not provided")
    else:
        await state.update_data(email=message.text)
    await confirm_registration(message, state)


async def confirm_registration(message: types.Message, state):
    data = await state.get_data()
    if db.get("Users", chat_id=message.chat.id):
        db.update("Users", updates={"phone_number": data["phone_number"],
                                    "email": data["email"],
                                    "full_name": data["full_name"],
                                    "address": data["country"] + ": " + data["address"]},
                  chat_id=message.chat.id)
    else:
        db.add("Users", chat_id=message.from_user.id, phone_number=data["phone_number"], email=data["email"],
               full_name=data["full_name"], address=data["address"], account_status="active")
        db.add("Notifications", for_user_id=message.from_user.id, notification=f"You successfully created account!",
               seen='false',
               time=get_now())

    await state.clear()
    await message.answer(f"Registration done ✅", reply_markup=ReplyKeyboardRemove())
    await greeting_message(message, state)


if __name__ == "__main__":
    dp.run_polling(bot)
