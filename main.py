import discord
from discord.ext import commands
import logging
from dotenv import load_dotenv
import os
import random
from datetime import datetime, timedelta
import pytz

load_dotenv()


############ Weapons Tables #############

LightW = [
"Light Sniper",
"Light Throwing Knives",
"Light M11",
"Light LH1",
"Light M26 Matter",
"Light Blunderbuss",
"Light ARN-220",
"Light Dagger",
"Light 93R",
"Light Sword",
"Light Bow",
"Light V95",
"Light XP-54"
]

MediumW = [
"Medium AKM",
"Medium Model 1887",
"Medium Famas",
"Medium Dual Blades",
"Medium Cerberus",
"Medium CL-40",
"Medium Crossbow",
"Medium P90",
"Medium CB-01 Repeater",
"Medium Shield",
"Medium Pike",
"Medium R. 357 Revolver",
"Medium FCAR"
]

HeavyW = [
"Heavy .50 Akimbo",
"Heavy MiniGun",
"Heavy SHAK50",
"Heavy KS-23",
"Heavy Flamethrower",
"Heavy MGL32",
"Heavy BFR Titan",
"Heavy Spear ",
"Heavy SledgeHammer",
"Heavy Lewis Gun",
"Heavy SA1216",
"Heavy M60"
]


Weapons = LightW + MediumW + HeavyW


############ Abilities Tables #############

AbilitiesLight = ["Light Invis",
"Light Dash",
"Light Grapple"
]

AbilitiesMedium = ["Medium Turret",
"Medium Heal",
"Medium Wibble",
"Medium Boop"
]

AbilitiesHeavy = ["Heavy Shield",
"Heavy Chain",
"Heavy Smash",
"Heavy Goo"

]





Abilities = AbilitiesLight + AbilitiesMedium + AbilitiesHeavy

############ Silly Modes Tables #############


Modes = [
"Snipers and Stabbers - One sniper, One backstabber",
"Live by the blade, die by the blade - One Minigun, One dual blades",
"https://youtu.be/YPX__g3LpUY?t=10 - No weapons or equipment with gunpowder",
"TF2 Special - Medium Heal Beam and Heavy Minigun",
"Chaos - One medium grenade launcher, One Heavy Grenade Launcher",
"Flame On - One Cerebus and One Flamethrower",
"GUN TIME"
]

############ Tokens and Functions #############

token = os.getenv('DISCORD_TOKEN')

handler = logging.FileHandler(filename='discord.log', encoding = 'utf-8', mode='w')

intents = discord.Intents.default()
intents.message_content = True
intents.members = True


bot = commands.Bot(command_prefix='!', intents=intents)


@bot.event
async def on_ready():
    print("We are ready to go")

bot.remove_command('help')
@bot.command(name="help", aliases=["HELP"])
async def help_me(ctx):
    embed = discord.Embed(
        title="Bot Commands",
        description="List of available commands for the bot:",
        color=discord.Color.blue()
    )
# You can group these by category or just list them
    embed.add_field(name="`!two`", value="How many people do we need still for 2v2v2s.", inline=False)
    embed.add_field(name="`!team`", value="Randomly splits members into teams. Input a number for the number of teams", inline=False)
    embed.add_field(name="`!weapon`", value="Selects random weapon for each player. Input a number for the number of weapons.", inline=False)
    embed.add_field(name="`!ability`", value="Selects random weapon for each player. Input a number for the number of abilities.", inline=False)
    embed.add_field(name="`!class`", value="Selects random class for each player. Input a number for the number of class.", inline=False)
    embed.add_field(name="`!classA`", value="Selects one random class for each L/M/H for each player.", inline=False)
    embed.add_field(name="`!mode`", value="Selects a random mode.", inline=False)
    embed.add_field(name="`!draft`", value="Selects a number of weapons for the team. Each player chooses one for the team. Input a number for the number of weapons.", inline=False)
    embed.add_field(name="`!when`", value="Sets up a poll for when to play next. Add a number (!when 2) to set the poll two hours in the future", inline=False)

    embed.set_footer(text="2v2v2s so fun")
    
   
    await ctx.send(embed=embed)
    


@bot.command(name="two", aliases=["Two", "TWO", "dos", "DOS"])
async def two_v_check(ctx):
    # Check if the user is actually in a voice channel
    if ctx.author.voice and ctx.author.voice.channel:
        voice_channel = ctx.author.voice.channel
        member_count = len(voice_channel.members)
        
        # Calculate how many more are needed for 6 people (2v2v2)
        needed = 6 - member_count
        
        if needed <= 0:
            await ctx.send(f"We have {member_count} people! Lets fucking go!")
        else:
            await ctx.send(f"We are {needed} away from 2v2v2s.")
    else:
        await ctx.send("You need to be in a voice channel to use this command!")



@bot.command(name="ability", aliases=["abilities", "Ability", "Abilities", "ABILITY", "ABILITIES"])
async def rand_ability(ctx, count: int = 1):
    if ctx.author.voice and ctx.author.voice.channel:
        # Limit count so the message doesn't get too long/broken
        count = max(1, min(count, 5)) 
        
        members = ctx.author.voice.channel.members
        lines = []
        
        for member in members:
            # random.sample picks multiple UNIQUE items from the list
            selected = random.sample(Abilities, count)
            # Join the choices with " | "
            choices_str = " | ".join(selected)
            lines.append(f"**{member.display_name}** -- {choices_str}")
        
        await ctx.send("\n".join(lines))
    else:
        await ctx.send("You need to be in a voice channel first!")



@bot.command(name="weapon", aliases=["WEAPON", "weapons", "Weapons", "WEAPONS"])
async def rand_weapon(ctx, count: int = 1):
    if ctx.author.voice and ctx.author.voice.channel:
        count = max(1, min(count, 5))
        
        members = ctx.author.voice.channel.members
        lines = []
        
        for member in members:
            # Using random.sample to ensure they don't get the same gun twice
            selected = random.sample(Weapons, count)
            choices_str = " | ".join(selected)
            lines.append(f"**{member.display_name}** -- {choices_str}")
        
        await ctx.send("\n".join(lines))
    else:
        await ctx.send("You need to be in a voice channel first!")



@bot.command(name="teams", aliases=["TEAMS", "Teams", "team", "Team", "TEAM"])
async def split_teams(ctx, num_teams: int):
    # 1. Check if user is in a voice channel
    if not ctx.author.voice or not ctx.author.voice.channel:
        return await ctx.send("You need to be in a voice channel to split teams!")

    members = ctx.author.voice.channel.members
    
    # 2. Basic validation
    if num_teams <= 1:
        return await ctx.send("You need at least 2 teams!")
    if num_teams > len(members):
        return await ctx.send(f"Not enough people to make {num_teams} teams!")

    # 3. Build as many rounds as possible where nobody is teamed with the same person twice
    names = [member.display_name for member in members]
    rounds = make_rounds(names, num_teams)

    # 4. Format the output (split into chunks to stay under Discord's 2000 char limit)
    chunks = [f"📊 **Teams Generated: {len(rounds)} round(s)**\n"]
    for r, teams in enumerate(rounds):
        block = f"\n__**Round {r+1}**__\n"
        for i, team_members in enumerate(teams):
            block += f"**Team {i+1}:** {', '.join(team_members)}\n"
        if len(chunks[-1]) + len(block) > 1900:
            chunks.append(block)
        else:
            chunks[-1] += block
    for chunk in chunks:
        await ctx.send(chunk)


def build_round(names, num_teams, partnered):
    # Team sizes match the old even split (e.g. 5 people / 2 teams -> 3 and 2)
    sizes = [len(names) // num_teams + (1 if i < len(names) % num_teams else 0) for i in range(num_teams)]
    teams = [[] for _ in range(num_teams)]
    order = random.sample(names, len(names))
    budget = [20000]  # give up on a round if the search takes too long

    def place(i):
        if i == len(order):
            return True
        budget[0] -= 1
        if budget[0] <= 0:
            return False
        person = order[i]
        tried_empty_sizes = set()
        for t in random.sample(range(num_teams), num_teams):
            if len(teams[t]) >= sizes[t]:
                continue
            if not teams[t]:
                # Empty teams of the same size are interchangeable, only try one
                if sizes[t] in tried_empty_sizes:
                    continue
                tried_empty_sizes.add(sizes[t])
            if any(other in partnered[person] for other in teams[t]):
                continue
            teams[t].append(person)
            if place(i + 1):
                return True
            teams[t].pop()
        return False

    return teams if place(0) else None


def make_rounds(names, num_teams, attempts=30, max_rounds=20):
    # Try several random orderings and keep the one that fits the most rounds
    best = []
    for _ in range(attempts):
        partnered = {name: set() for name in names}
        rounds = []
        while len(rounds) < max_rounds:
            teams = build_round(names, num_teams, partnered)
            if teams is None:
                break
            for team in teams:
                for person in team:
                    partnered[person].update(p for p in team if p != person)
            rounds.append(teams)
        if len(rounds) > len(best):
            best = rounds
    return best

@bot.command(name="class", aliases=["Class", "CLASS"])
async def rand_all_classes(ctx):
    if ctx.author.voice and ctx.author.voice.channel:
        members = ctx.author.voice.channel.members
        lines = []
        
        for member in members:
            # Pick one
            l_pick = random.choice(LightW)
            m_pick = random.choice(MediumW)
            h_pick = random.choice(HeavyW)
            
            # Combine them with the | separator
            choices_str = f"{l_pick} | {m_pick} | {h_pick}"
            lines.append(f"**{member.display_name}** -- {choices_str}")
        
        await ctx.send("\n".join(lines))
    else:
        await ctx.send("You need to be in a voice channel first!")



@bot.command(name="classA", aliases=["ClassA", "CLASSA"])
async def rand_all_classes(ctx):
    if ctx.author.voice and ctx.author.voice.channel:
        members = ctx.author.voice.channel.members
        lines = []
        
        for member in members:
            # Pick one
            l_pick = random.choice(AbilitiesLight)
            m_pick = random.choice(AbilitiesMedium)
            h_pick = random.choice(AbilitiesHeavy)
            
            # Combine them with the | separator
            choices_str = f"{l_pick} | {m_pick} | {h_pick}"
            lines.append(f"**{member.display_name}** -- {choices_str}")
        
        await ctx.send("\n".join(lines))
    else:
        await ctx.send("You need to be in a voice channel first!")



@bot.command(name="draft", aliases=["Draft", "DRAFT"])
async def weapon_draft(ctx, count: int = 2):
    # 1. Validation: Check if we have enough weapons in the list
    if count < 1:
        return await ctx.send("You need to draft at least 1 weapon!")
    
    if count > len(Weapons):
        return await ctx.send(f"I only have {len(Weapons)} weapons available to draft.")

    # 2. Shuffle and pick
    import random
    # We use random.sample here—it's cleaner than shuffling the whole list 
    # and then slicing it since we only need one "team's" worth.
    selected_weapons = random.sample(list(Weapons), count)

    # 3. Build the response message
    response = "## ⚔️ Weapon Draft Results\n"
    weapon_list_str = ", ".join(selected_weapons)
    
    response += f"**Drafted Weapons:** {weapon_list_str}"

    await ctx.send(response)



@bot.command(name="mode", aliases=["Mode", "modes", "MODES", "Chodes"])
async def pick_mode(ctx):
    selected_mode = random.choice(Modes)
    
    # Check if Gun Time rolled
    if selected_mode == "GUN TIME":
        # Pull one random weapon from your big Weapons list
        bonus_weapon = random.choice(Weapons)
        response = f"**{selected_mode}** (Weapon: **{bonus_weapon}**)"
    else:
        # Standard response for regular modes
        response = f"**{selected_mode}**"
        
    await ctx.send(response)

@bot.command(name="when", aliases=["When", "WHEN"])
async def when(ctx, offset: int = 0):
    try:
        central = pytz.timezone("America/Chicago")
        pacific = pytz.timezone("America/Los_Angeles")

        now_central = datetime.now(central)

        if now_central.minute < 30:
            first_slot = now_central.replace(minute=30, second=0, microsecond=0)
        else:
            first_slot = now_central.replace(minute=0, second=0, microsecond=0) + timedelta(hours=1)

        if offset > 0:
            first_slot += timedelta(hours=offset)

        def fmt_time(dt, tz_name):
            hour = dt.hour % 12 or 12
            ampm = "AM" if dt.hour < 12 else "PM"
            label = "Central" if tz_name == "America/Chicago" else "Pacific"
            if dt.minute == 0:
                return f"{hour} {ampm} {label}"
            return f"{hour}:{dt.strftime('%M')} {ampm} {label}"

        poll = discord.Poll(
            question="When works for you?",
            duration=timedelta(hours=24),
            multiple=True,
        )

        if offset == 0:
            poll.add_answer(text="Now")

        for i in range(6):
            slot_c = first_slot + timedelta(minutes=30 * i)
            slot_p = slot_c.astimezone(pacific)
            label = f"{fmt_time(slot_c, 'America/Chicago')} / {fmt_time(slot_p, 'America/Los_Angeles')}"
            poll.add_answer(text=label)

        await ctx.send(poll=poll)

    except Exception as e:
        import traceback
        await ctx.send(f"Error: {e}")
        traceback.print_exc()


bot.run(token, log_handler=handler, log_level=logging.DEBUG)

