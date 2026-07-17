import discord
from discord.ext import commands
from discord import app_commands
import json
import os


class OwnerCog(commands.Cog):
    """أوامر خاصة بمالك البوت فقط"""
    
    # معرف مالك البوت - سيتم تحديثه تلقائياً عند أول استخدام
    OWNER_ID = None
    OWNER_USERNAME = "wc2a_"
    
    def __init__(self, bot: commands.Bot):
        self.bot = bot
    
    async def cog_load(self):
        """تحميل الـ Cog وتعيين معرف المالك"""
        # البحث عن المستخدم من خلال اسم المستخدم
        try:
            owner_user = discord.utils.get(self.bot.users, name=self.OWNER_USERNAME)
            if owner_user:
                OwnerCog.OWNER_ID = owner_user.id
                print(f"✅ تم تعيين مالك البوت: {self.OWNER_USERNAME} (ID: {owner_user.id})")
        except Exception as e:
            print(f"⚠️ لم يتمكن من العثور على المالك: {e}")
    
    def is_owner(self, user_id: int) -> bool:
        """التحقق من أن المستخدم هو مالك البوت"""
        return user_id == OwnerCog.OWNER_ID or user_id == self.bot.owner_id
    
    async def owner_check(self, interaction: discord.Interaction) -> bool:
        """فحص ما إذا كان المستخدم مالك البوت"""
        if not self.is_owner(interaction.user.id):
            await interaction.response.send_message(
                f"❌ هذا الأمر خاص بمالك البوت فقط ({self.OWNER_USERNAME})",
                ephemeral=True
            )
            return False
        return True
    
    @app_commands.command(name="owner_panel", description="لوحة تحكم مالك البوت")
    async def owner_panel(self, interaction: discord.Interaction):
        """لوحة تحكم خاصة بمالك البوت"""
        if not await self.owner_check(interaction):
            return
        
        await interaction.response.defer()
        
        embed = discord.Embed(
            title="🔐 لوحة تحكم مالك البوت",
            description=f"مرحباً بك في لوحة التحكم الخاصة {self.OWNER_USERNAME}",
            color=discord.Color.gold()
        )
        
        embed.add_field(
            name="👤 معلومات المالك",
            value=f"**الاسم:** {self.OWNER_USERNAME}\n**المعرف:** {interaction.user.id}",
            inline=False
        )
        
        embed.add_field(
            name="📊 معلومات البوت",
            value=f"**اسم البوت:** {self.bot.user.name}\n**معرف البوت:** {self.bot.user.id}\n**السيرفرات:** {len(self.bot.guilds)}",
            inline=False
        )
        
        embed.add_field(
            name="⚙️ الأوامر المتاحة",
            value="`/bot_stats` - إحصائيات البوت\n`/owner_reload` - إعادة تحميل البوت\n`/owner_shutdown` - إيقاف البوت\n`/owner_announce` - إرسال إعلان عام",
            inline=False
        )
        
        await interaction.followup.send(embed=embed)
    
    @app_commands.command(name="bot_stats", description="عرض إحصائيات البوت - خاص بالمالك فقط")
    async def bot_stats(self, interaction: discord.Interaction):
        """عرض إحصائيات مفصلة عن البوت"""
        if not await self.owner_check(interaction):
            return
        
        await interaction.response.defer()
        
        from database.db_manager import db
        
        # جمع الإحصائيات
        all_deals = await db.get_all_deals()
        
        total_users = len(self.bot.users)
        total_guilds = len(self.bot.guilds)
        total_channels = sum(len(guild.channels) for guild in self.bot.guilds)
        
        completed_deals = len([d for d in all_deals if d['status'] == 'completed'])
        disputed_deals = len([d for d in all_deals if d['status'] == 'disputed'])
        total_volume = sum([d['price'] for d in all_deals if d['status'] == 'completed'])
        
        embed = discord.Embed(
            title="📊 إحصائيات البوت",
            color=discord.Color.blue()
        )
        
        embed.add_field(name="👥 إجمالي المستخدمين", value=str(total_users), inline=True)
        embed.add_field(name="🏢 إجمالي السيرفرات", value=str(total_guilds), inline=True)
        embed.add_field(name="💬 إجمالي القنوات", value=str(total_channels), inline=True)
        
        embed.add_field(name="📈 إجمالي الصفقات", value=str(len(all_deals)), inline=True)
        embed.add_field(name="✅ الصفقات المكتملة", value=str(completed_deals), inline=True)
        embed.add_field(name="⚠️ الصفقات المتنازع عليها", value=str(disputed_deals), inline=True)
        
        embed.add_field(name="💰 حجم التداول الكلي", value=f"{total_volume} كريدت", inline=False)
        
        # معلومات الاتصال
        ping = round(self.bot.latency * 1000)
        embed.add_field(name="⚡ Ping", value=f"{ping}ms", inline=True)
        
        await interaction.followup.send(embed=embed)
    
    @app_commands.command(name="owner_reload", description="إعادة تحميل جميع الـ Cogs - خاص بالمالك فقط")
    async def owner_reload(self, interaction: discord.Interaction):
        """إعادة تحميل جميع الـ Cogs"""
        if not await self.owner_check(interaction):
            return
        
        await interaction.response.defer()
        
        try:
            cogs_dir = 'cogs'
            reloaded_count = 0
            failed_cogs = []
            
            for filename in os.listdir(cogs_dir):
                if filename.endswith('.py') and filename != '__init__.py':
                    cog_name = filename[:-3]
                    try:
                        await self.bot.reload_extension(f'cogs.{cog_name}')
                        reloaded_count += 1
                    except Exception as e:
                        failed_cogs.append(f"{cog_name}: {str(e)}")
            
            embed = discord.Embed(
                title="✅ تم إعادة التحميل",
                color=discord.Color.green()
            )
            embed.add_field(name="تم تحميل", value=f"{reloaded_count} Cogs", inline=False)
            
            if failed_cogs:
                embed.add_field(name="❌ فشل تحميل", value="\n".join(failed_cogs), inline=False)
                embed.color = discord.Color.orange()
            
            await interaction.followup.send(embed=embed)
        
        except Exception as e:
            embed = discord.Embed(
                title="❌ خطأ في إعادة التحميل",
                description=str(e),
                color=discord.Color.red()
            )
            await interaction.followup.send(embed=embed)
    
    @app_commands.command(name="owner_shutdown", description="إيقاف البوت - خاص بالمالك فقط")
    async def owner_shutdown(self, interaction: discord.Interaction):
        """إيقاف البوت بأمان"""
        if not await self.owner_check(interaction):
            return
        
        await interaction.response.defer()
        
        embed = discord.Embed(
            title="🛑 جاري إيقاف البوت",
            description="سيتم إيقاف البوت في لحظات...",
            color=discord.Color.red()
        )
        
        await interaction.followup.send(embed=embed)
        
        from database.db_manager import db
        await db.close()
        print("✅ تم إغلاق قاعدة البيانات")
        print("🛑 جاري إيقاف البوت...")
        
        await self.bot.close()
    
    @app_commands.command(name="owner_announce", description="إرسال إعلان عام - خاص بالمالك فقط")
    @app_commands.describe(
        title="عنوان الإعلان",
        message="محتوى الإعلان"
    )
    async def owner_announce(self, interaction: discord.Interaction, title: str, message: str):
        """إرسال إعلان عام لجميع السيرفرات"""
        if not await self.owner_check(interaction):
            return
        
        await interaction.response.defer()
        
        from database.db_manager import db
        
        sent_count = 0
        failed_count = 0
        
        for guild in self.bot.guilds:
            try:
                # محاولة الكتابة في قناة السجلات أو القناة الأولى
                settings = await db.get_guild_settings(guild.id)
                
                if settings and settings['log_channel_id']:
                    channel = self.bot.get_channel(settings['log_channel_id'])
                else:
                    # استخدام أول قناة كتابة
                    channel = next((ch for ch in guild.text_channels if ch.permissions_for(guild.me).send_messages), None)
                
                if channel:
                    embed = discord.Embed(
                        title=f"📢 {title}",
                        description=message,
                        color=discord.Color.gold()
                    )
                    embed.set_footer(text="إعلان من مالك البوت")
                    
                    await channel.send(embed=embed)
                    sent_count += 1
            except Exception as e:
                failed_count += 1
                print(f"فشل الإرسال إلى {guild.name}: {e}")
        
        embed = discord.Embed(
            title="✅ تم الإعلان",
            color=discord.Color.green()
        )
        embed.add_field(name="تم الإرسال إلى", value=f"{sent_count} سيرفر", inline=True)
        embed.add_field(name="فشل الإرسال إلى", value=f"{failed_count} سيرفر", inline=True)
        
        await interaction.followup.send(embed=embed)
    
    @app_commands.command(name="owner_clear_cache", description="مسح ذاكرة التخزين المؤقت - خاص بالمالك فقط")
    async def owner_clear_cache(self, interaction: discord.Interaction):
        """مسح ذاكرة التخزين المؤقت"""
        if not await self.owner_check(interaction):
            return
        
        await interaction.response.defer()
        
        try:
            # مسح البيانات المؤقتة من البوت
            if hasattr(self.bot, 'deal_setup'):
                delattr(self.bot, 'deal_setup')
            
            embed = discord.Embed(
                title="✅ تم مسح الذاكرة",
                description="تم مسح ذاكرة التخزين المؤقت بنجاح",
                color=discord.Color.green()
            )
            
            await interaction.followup.send(embed=embed)
        
        except Exception as e:
            embed = discord.Embed(
                title="❌ خطأ",
                description=str(e),
                color=discord.Color.red()
            )
            await interaction.followup.send(embed=embed)


async def setup(bot: commands.Bot):
    await bot.add_cog(OwnerCog(bot))
