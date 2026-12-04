.class public Lcom/android/internal/util/bg/GamesPropsUtils;
.super Ljava/lang/Object;


# static fields
.field private static final DEBUG:Z

.field private static final TAG:Ljava/lang/String;

.field private static final packagesToChangeBS4:[Ljava/lang/String;

.field private static final packagesToChangeIQ11:[Ljava/lang/String;

.field private static final packagesToChangeK80P:[Ljava/lang/String;

.field private static final packagesToChangeMI13P:[Ljava/lang/String;

.field private static final packagesToChangeNX769J:[Ljava/lang/String;

.field private static final packagesToChangeOP9P:[Ljava/lang/String;

.field private static final packagesToChangeROG3:[Ljava/lang/String;

.field private static final packagesToChangeROG8P:[Ljava/lang/String;

.field private static final packagesToChangeRealmeP3:[Ljava/lang/String;

.field private static final packagesToChangeS24U:[Ljava/lang/String;

.field private static final packagesToChangeTB9707F:[Ljava/lang/String;

.field private static final packagesToChangeXP5:[Ljava/lang/String;

.field private static final propsToChangeBS4:Ljava/util/Map;
    .annotation system Ldalvik/annotation/Signature;
        value = {
            "Ljava/util/Map<",
            "Ljava/lang/String;",
            "Ljava/lang/Object;",
            ">;"
        }
    .end annotation
.end field

.field private static final propsToChangeIQ11:Ljava/util/Map;
    .annotation system Ldalvik/annotation/Signature;
        value = {
            "Ljava/util/Map<",
            "Ljava/lang/String;",
            "Ljava/lang/Object;",
            ">;"
        }
    .end annotation
.end field

.field private static final propsToChangeK80P:Ljava/util/Map;
    .annotation system Ldalvik/annotation/Signature;
        value = {
            "Ljava/util/Map<",
            "Ljava/lang/String;",
            "Ljava/lang/Object;",
            ">;"
        }
    .end annotation
.end field

.field private static final propsToChangeMI13P:Ljava/util/Map;
    .annotation system Ldalvik/annotation/Signature;
        value = {
            "Ljava/util/Map<",
            "Ljava/lang/String;",
            "Ljava/lang/Object;",
            ">;"
        }
    .end annotation
.end field

.field private static final propsToChangeNX769J:Ljava/util/Map;
    .annotation system Ldalvik/annotation/Signature;
        value = {
            "Ljava/util/Map<",
            "Ljava/lang/String;",
            "Ljava/lang/Object;",
            ">;"
        }
    .end annotation
.end field

.field private static final propsToChangeOP9P:Ljava/util/Map;
    .annotation system Ldalvik/annotation/Signature;
        value = {
            "Ljava/util/Map<",
            "Ljava/lang/String;",
            "Ljava/lang/Object;",
            ">;"
        }
    .end annotation
.end field

.field private static final propsToChangeROG3:Ljava/util/Map;
    .annotation system Ldalvik/annotation/Signature;
        value = {
            "Ljava/util/Map<",
            "Ljava/lang/String;",
            "Ljava/lang/Object;",
            ">;"
        }
    .end annotation
.end field

.field private static final propsToChangeROG8P:Ljava/util/Map;
    .annotation system Ldalvik/annotation/Signature;
        value = {
            "Ljava/util/Map<",
            "Ljava/lang/String;",
            "Ljava/lang/Object;",
            ">;"
        }
    .end annotation
.end field

.field private static final propsToChangeRealmeP3:Ljava/util/Map;
    .annotation system Ldalvik/annotation/Signature;
        value = {
            "Ljava/util/Map<",
            "Ljava/lang/String;",
            "Ljava/lang/Object;",
            ">;"
        }
    .end annotation
.end field

.field private static final propsToChangeS24U:Ljava/util/Map;
    .annotation system Ldalvik/annotation/Signature;
        value = {
            "Ljava/util/Map<",
            "Ljava/lang/String;",
            "Ljava/lang/Object;",
            ">;"
        }
    .end annotation
.end field

.field private static final propsToChangeTB9707F:Ljava/util/Map;
    .annotation system Ldalvik/annotation/Signature;
        value = {
            "Ljava/util/Map<",
            "Ljava/lang/String;",
            "Ljava/lang/Object;",
            ">;"
        }
    .end annotation
.end field

.field private static final propsToChangeXP5:Ljava/util/Map;
    .annotation system Ldalvik/annotation/Signature;
        value = {
            "Ljava/util/Map<",
            "Ljava/lang/String;",
            "Ljava/lang/Object;",
            ">;"
        }
    .end annotation
.end field


# direct methods
.method static constructor <clinit>()V
    .registers 17

    const-class v0, Lcom/android/internal/util/bg/GamesPropsUtils;

    invoke-virtual {v0}, Ljava/lang/Class;->getSimpleName()Ljava/lang/String;

    move-result-object v0

    sput-object v0, Lcom/android/internal/util/bg/GamesPropsUtils;->TAG:Ljava/lang/String;

    new-instance v0, Ljava/util/HashMap;

    invoke-direct {v0}, Ljava/util/HashMap;-><init>()V

    const-string v1, "MODEL"

    const-string v2, "SHARK PRS-A0"

    invoke-interface {v0, v1, v2}, Ljava/util/Map;->put(Ljava/lang/Object;Ljava/lang/Object;)Ljava/lang/Object;

    const-string v1, "MANUFACTURER"

    const-string v2, "blackshark"

    invoke-interface {v0, v1, v2}, Ljava/util/Map;->put(Ljava/lang/Object;Ljava/lang/Object;)Ljava/lang/Object;

    sput-object v0, Lcom/android/internal/util/bg/GamesPropsUtils;->propsToChangeBS4:Ljava/util/Map;

    const-string v1, "com.proximabeta.mf.uamo"

    filled-new-array {v1}, [Ljava/lang/String;

    move-result-object v0

    sput-object v0, Lcom/android/internal/util/bg/GamesPropsUtils;->packagesToChangeBS4:[Ljava/lang/String;

    new-instance v0, Ljava/util/HashMap;

    invoke-direct {v0}, Ljava/util/HashMap;-><init>()V

    const-string v1, "MODEL"

    const-string v2, "RMX5070"

    invoke-interface {v0, v1, v2}, Ljava/util/Map;->put(Ljava/lang/Object;Ljava/lang/Object;)Ljava/lang/Object;

    const-string v1, "MANUFACTURER"

    const-string v2, "realme"

    invoke-interface {v0, v1, v2}, Ljava/util/Map;->put(Ljava/lang/Object;Ljava/lang/Object;)Ljava/lang/Object;

    sput-object v0, Lcom/android/internal/util/bg/GamesPropsUtils;->propsToChangeRealmeP3:Ljava/util/Map;

    const-string v1, "com.dts.freefireth"

    const-string v2, "com.dts.freefiremax"

    filled-new-array {v1, v2}, [Ljava/lang/String;

    move-result-object v0

    sput-object v0, Lcom/android/internal/util/bg/GamesPropsUtils;->packagesToChangeRealmeP3:[Ljava/lang/String;

    new-instance v0, Ljava/util/HashMap;

    invoke-direct {v0}, Ljava/util/HashMap;-><init>()V

    const-string v1, "MODEL"

    const-string v2, "V2243A"

    invoke-interface {v0, v1, v2}, Ljava/util/Map;->put(Ljava/lang/Object;Ljava/lang/Object;)Ljava/lang/Object;

    const-string v1, "MANUFACTURER"

    const-string v2, "vivo"

    invoke-interface {v0, v1, v2}, Ljava/util/Map;->put(Ljava/lang/Object;Ljava/lang/Object;)Ljava/lang/Object;

    const-string v1, "BRAND"

    invoke-interface {v0, v1, v2}, Ljava/util/Map;->put(Ljava/lang/Object;Ljava/lang/Object;)Ljava/lang/Object;

    sput-object v0, Lcom/android/internal/util/bg/GamesPropsUtils;->propsToChangeIQ11:Ljava/util/Map;

    const-string v1, "com.tencent.KiHan"

    const-string v2, "com.tencent.tmgp.cf"

    const-string v3, "com.tencent.tmgp.cod"

    const-string v4, "com.tencent.tmgp.gnyx"

    filled-new-array {v1, v2, v3, v4}, [Ljava/lang/String;

    move-result-object v0

    sput-object v0, Lcom/android/internal/util/bg/GamesPropsUtils;->packagesToChangeIQ11:[Ljava/lang/String;

    new-instance v0, Ljava/util/HashMap;

    invoke-direct {v0}, Ljava/util/HashMap;-><init>()V

    const-string v1, "MODEL"

    const-string v2, "24122RKC7C"

    invoke-interface {v0, v1, v2}, Ljava/util/Map;->put(Ljava/lang/Object;Ljava/lang/Object;)Ljava/lang/Object;

    const-string v1, "MANUFACTURER"

    const-string v2, "Xiaomi"

    invoke-interface {v0, v1, v2}, Ljava/util/Map;->put(Ljava/lang/Object;Ljava/lang/Object;)Ljava/lang/Object;

    const-string v1, "BRAND"

    invoke-interface {v0, v1, v2}, Ljava/util/Map;->put(Ljava/lang/Object;Ljava/lang/Object;)Ljava/lang/Object;

    sput-object v0, Lcom/android/internal/util/bg/GamesPropsUtils;->propsToChangeK80P:Ljava/util/Map;

    const-string v1, "com.rekoo.pubgm"

    const-string v2, "com.garena.game.df"

    const-string v3, "com.proxima.dfm"

    filled-new-array {v1, v2, v3}, [Ljava/lang/String;

    move-result-object v0

    sput-object v0, Lcom/android/internal/util/bg/GamesPropsUtils;->packagesToChangeK80P:[Ljava/lang/String;

    new-instance v0, Ljava/util/HashMap;

    invoke-direct {v0}, Ljava/util/HashMap;-><init>()V

    const-string v1, "MODEL"

    const-string v2, "2210132C"

    invoke-interface {v0, v1, v2}, Ljava/util/Map;->put(Ljava/lang/Object;Ljava/lang/Object;)Ljava/lang/Object;

    const-string v1, "MANUFACTURER"

    const-string v2, "Xiaomi"

    invoke-interface {v0, v1, v2}, Ljava/util/Map;->put(Ljava/lang/Object;Ljava/lang/Object;)Ljava/lang/Object;

    const-string v1, "BRAND"

    invoke-interface {v0, v1, v2}, Ljava/util/Map;->put(Ljava/lang/Object;Ljava/lang/Object;)Ljava/lang/Object;

    sput-object v0, Lcom/android/internal/util/bg/GamesPropsUtils;->propsToChangeMI13P:Ljava/util/Map;

    const-string v1, "com.levelinfinite.sgameGlobal"

    const-string v2, "com.tencent.tmgp.sgame"

    filled-new-array {v1, v2}, [Ljava/lang/String;

    move-result-object v0

    sput-object v0, Lcom/android/internal/util/bg/GamesPropsUtils;->packagesToChangeMI13P:[Ljava/lang/String;

    new-instance v0, Ljava/util/HashMap;

    invoke-direct {v0}, Ljava/util/HashMap;-><init>()V

    const-string v1, "MODEL"

    const-string v2, "NX769J"

    invoke-interface {v0, v1, v2}, Ljava/util/Map;->put(Ljava/lang/Object;Ljava/lang/Object;)Ljava/lang/Object;

    const-string v1, "MANUFACTURER"

    const-string v2, "nubia"

    invoke-interface {v0, v1, v2}, Ljava/util/Map;->put(Ljava/lang/Object;Ljava/lang/Object;)Ljava/lang/Object;

    const-string v1, "BRAND"

    invoke-interface {v0, v1, v2}, Ljava/util/Map;->put(Ljava/lang/Object;Ljava/lang/Object;)Ljava/lang/Object;

    sput-object v0, Lcom/android/internal/util/bg/GamesPropsUtils;->propsToChangeNX769J:Ljava/util/Map;

    const-string v1, "com.activision.callofduty.warzone"

    const-string v2, "com.ea.gp.apexlegendsmobilefps"

    filled-new-array {v1, v2}, [Ljava/lang/String;

    move-result-object v0

    sput-object v0, Lcom/android/internal/util/bg/GamesPropsUtils;->packagesToChangeNX769J:[Ljava/lang/String;

    new-instance v0, Ljava/util/HashMap;

    invoke-direct {v0}, Ljava/util/HashMap;-><init>()V

    const-string v1, "MODEL"

    const-string v2, "SM-S928B"

    invoke-interface {v0, v1, v2}, Ljava/util/Map;->put(Ljava/lang/Object;Ljava/lang/Object;)Ljava/lang/Object;

    const-string v1, "MANUFACTURER"

    const-string v2, "Xiaomi"

    invoke-interface {v0, v1, v2}, Ljava/util/Map;->put(Ljava/lang/Object;Ljava/lang/Object;)Ljava/lang/Object;

    const-string v1, "BRAND"

    invoke-interface {v0, v1, v2}, Ljava/util/Map;->put(Ljava/lang/Object;Ljava/lang/Object;)Ljava/lang/Object;

    sput-object v0, Lcom/android/internal/util/bg/GamesPropsUtils;->propsToChangeS24U:Ljava/util/Map;

    const-string v1, "com.tt"

    const-string v2, "cim.gdt"

    const-string v3, "com.blizzard.diablo.immortal"

    const-string v4, "com.levelinfinite.nikke.global"

    const-string v5, "com.mobile.legends"

    const-string v6, "com.netease.lztgglobal"

    const-string v7, "com.pubg.imobile"

    const-string v8, "com.pubg.krmobile"

    const-string v9, "com.tencent.igfit"

    const-string v10, "com.riotgames.league.wildrift"

    const-string v11, "com.riotgames.league.wildrifttw"

    const-string v12, "com.riotgames.league.wildriftvn"

    const-string v13, "com.tencent.ig"

    const-string v14, "com.tencent.tmgp.pubgmhd"

    const-string v15, "com.vng.pubgmobile"

    filled-new-array/range {v1 .. v15}, [Ljava/lang/String;

    move-result-object v0

    sput-object v0, Lcom/android/internal/util/bg/GamesPropsUtils;->packagesToChangeS24U:[Ljava/lang/String;

    new-instance v0, Ljava/util/HashMap;

    invoke-direct {v0}, Ljava/util/HashMap;-><init>()V

    const-string v1, "MODEL"

    const-string v2, "LE2101"

    invoke-interface {v0, v1, v2}, Ljava/util/Map;->put(Ljava/lang/Object;Ljava/lang/Object;)Ljava/lang/Object;

    const-string v1, "MANUFACTURER"

    const-string v2, "OnePlus"

    invoke-interface {v0, v1, v2}, Ljava/util/Map;->put(Ljava/lang/Object;Ljava/lang/Object;)Ljava/lang/Object;

    sput-object v0, Lcom/android/internal/util/bg/GamesPropsUtils;->propsToChangeOP9P:Ljava/util/Map;

    const-string v1, "com.epicgames.fortnite"

    const-string v2, "com.epicgames.portal"

    const-string v3, "com.tencent.lolm"

    const-string v4, "jp.konami.pesam"

    filled-new-array {v1, v2, v3, v4}, [Ljava/lang/String;

    move-result-object v0

    sput-object v0, Lcom/android/internal/util/bg/GamesPropsUtils;->packagesToChangeOP9P:[Ljava/lang/String;

    new-instance v0, Ljava/util/HashMap;

    invoke-direct {v0}, Ljava/util/HashMap;-><init>()V

    const-string v1, "MODEL"

    const-string v2, "ASUS_I003D"

    invoke-interface {v0, v1, v2}, Ljava/util/Map;->put(Ljava/lang/Object;Ljava/lang/Object;)Ljava/lang/Object;

    const-string v1, "MANUFACTURER"

    const-string v2, "asus"

    invoke-interface {v0, v1, v2}, Ljava/util/Map;->put(Ljava/lang/Object;Ljava/lang/Object;)Ljava/lang/Object;

    sput-object v0, Lcom/android/internal/util/bg/GamesPropsUtils;->propsToChangeROG3:Ljava/util/Map;

    const-string v1, "com.ea.gp.fifamobile"

    filled-new-array {v1}, [Ljava/lang/String;

    move-result-object v0

    sput-object v0, Lcom/android/internal/util/bg/GamesPropsUtils;->packagesToChangeROG3:[Ljava/lang/String;

    new-instance v0, Ljava/util/HashMap;

    invoke-direct {v0}, Ljava/util/HashMap;-><init>()V

    const-string v1, "MODEL"

    const-string v2, "TB-9707F"

    invoke-interface {v0, v1, v2}, Ljava/util/Map;->put(Ljava/lang/Object;Ljava/lang/Object;)Ljava/lang/Object;

    const-string v1, "MANUFACTURER"

    const-string v2, "Lenovo"

    invoke-interface {v0, v1, v2}, Ljava/util/Map;->put(Ljava/lang/Object;Ljava/lang/Object;)Ljava/lang/Object;

    sput-object v0, Lcom/android/internal/util/bg/GamesPropsUtils;->propsToChangeTB9707F:Ljava/util/Map;

    const-string v1, "com.activision.callofduty.shooter"

    const-string v2, "com.garena.game.codm"

    const-string v3, "com.vng.codmvn"

    const-string v4, "com.tencent.tmgp.kr.codm"

    const-string v5, "com.riotgames.league.teamfighttactics"

    const-string v6, "com.riotgames.league.teamfighttacticstw"

    const-string v7, "com.riotgames.league.teamfighttacticsvn"

    filled-new-array/range {v1 .. v7}, [Ljava/lang/String;

    move-result-object v0

    sput-object v0, Lcom/android/internal/util/bg/GamesPropsUtils;->packagesToChangeTB9707F:[Ljava/lang/String;

    new-instance v0, Ljava/util/HashMap;

    invoke-direct {v0}, Ljava/util/HashMap;-><init>()V

    const-string v1, "MODEL"

    const-string v2, "SO-52A"

    invoke-interface {v0, v1, v2}, Ljava/util/Map;->put(Ljava/lang/Object;Ljava/lang/Object;)Ljava/lang/Object;

    const-string v1, "MANUFACTURER"

    const-string v2, "Sony"

    invoke-interface {v0, v1, v2}, Ljava/util/Map;->put(Ljava/lang/Object;Ljava/lang/Object;)Ljava/lang/Object;

    sput-object v0, Lcom/android/internal/util/bg/GamesPropsUtils;->propsToChangeXP5:Ljava/util/Map;

    const-string v1, "com.gameloft.android.ANMP.GloftA9HM"

    const-string v2, "com.madfingergames.legends"

    filled-new-array {v1, v2}, [Ljava/lang/String;

    move-result-object v0

    sput-object v0, Lcom/android/internal/util/bg/GamesPropsUtils;->packagesToChangeXP5:[Ljava/lang/String;

    new-instance v0, Ljava/util/HashMap;

    invoke-direct {v0}, Ljava/util/HashMap;-><init>()V

    const-string v1, "MODEL"

    const-string v2, "ASUS_AI2401_A"

    invoke-interface {v0, v1, v2}, Ljava/util/Map;->put(Ljava/lang/Object;Ljava/lang/Object;)Ljava/lang/Object;

    const-string v1, "MANUFACTURER"

    const-string v2, "asus"

    invoke-interface {v0, v1, v2}, Ljava/util/Map;->put(Ljava/lang/Object;Ljava/lang/Object;)Ljava/lang/Object;

    const-string v1, "BRAND"

    invoke-interface {v0, v1, v2}, Ljava/util/Map;->put(Ljava/lang/Object;Ljava/lang/Object;)Ljava/lang/Object;

    sput-object v0, Lcom/android/internal/util/bg/GamesPropsUtils;->propsToChangeROG8P:Ljava/util/Map;

    const-string v1, "com.miHoYo.GenshinImpact"

    const-string v2, "com.HoYoverse.hkrpgoversea"

    const-string v3, "com.carxtech.sr"

    const-string v4, "com.kurogame.wutheringwaves.global"

    const-string v5, "com.miraclegames.farlight84"

    const-string v6, "com.netease.racerna"

    filled-new-array/range {v1 .. v6}, [Ljava/lang/String;

    move-result-object v0

    sput-object v0, Lcom/android/internal/util/bg/GamesPropsUtils;->packagesToChangeROG8P:[Ljava/lang/String;

    return-void
.end method

.method public constructor <init>()V
    .registers 1

    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    return-void
.end method

.method public static dlog(Ljava/lang/String;)V
    .registers 1

    return-void
.end method

.method private static setPropValue(Ljava/lang/String;Ljava/lang/Object;)V
    .registers 5

    :try_start_0
    const-class v0, Landroid/os/Build;

    invoke-virtual {v0, p0}, Ljava/lang/Class;->getDeclaredField(Ljava/lang/String;)Ljava/lang/reflect/Field;

    move-result-object v0

    const/4 v1, 0x1

    invoke-virtual {v0, v1}, Ljava/lang/reflect/Field;->setAccessible(Z)V

    const/4 v1, 0x0

    invoke-virtual {v0, v1, p1}, Ljava/lang/reflect/Field;->set(Ljava/lang/Object;Ljava/lang/Object;)V

    const/4 p1, 0x0

    invoke-virtual {v0, p1}, Ljava/lang/reflect/Field;->setAccessible(Z)V
    :try_end_12
    .catch Ljava/lang/NoSuchFieldException; {:try_start_0 .. :try_end_12} :catch_13
    .catch Ljava/lang/IllegalAccessException; {:try_start_0 .. :try_end_12} :catch_13

    goto :goto_2c

    :catch_13
    move-exception p1

    sget-object v0, Lcom/android/internal/util/bg/GamesPropsUtils;->TAG:Ljava/lang/String;

    new-instance v1, Ljava/lang/StringBuilder;

    invoke-direct {v1}, Ljava/lang/StringBuilder;-><init>()V

    const-string v2, "Failed to set prop "

    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v1

    invoke-virtual {v1, p0}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object p0

    invoke-virtual {p0}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object p0

    invoke-static {v0, p0, p1}, Landroid/util/Log;->e(Ljava/lang/String;Ljava/lang/String;Ljava/lang/Throwable;)I

    :goto_2c
    return-void
.end method

.method public static setProps(Landroid/content/Context;)V
    .registers 4

    invoke-virtual {p0}, Landroid/content/Context;->getPackageName()Ljava/lang/String;

    move-result-object p0

    if-eqz p0, :cond_d9

    invoke-virtual {p0}, Ljava/lang/String;->isEmpty()Z

    move-result v0

    if-eqz v0, :cond_e

    goto/16 :goto_d9

    :cond_e
    const-string v0, "persist.sys.props.games"

    const/4 v1, 0x1

    invoke-static {v0, v1}, Landroid/os/SystemProperties;->getBoolean(Ljava/lang/String;Z)Z

    move-result v0

    if-nez v0, :cond_18

    return-void

    :cond_18
    sget-object v0, Lcom/android/internal/util/bg/GamesPropsUtils;->packagesToChangeBS4:[Ljava/lang/String;

    invoke-static {v0}, Ljava/util/Arrays;->asList([Ljava/lang/Object;)Ljava/util/List;

    move-result-object v0

    invoke-interface {v0, p0}, Ljava/util/List;->contains(Ljava/lang/Object;)Z

    move-result v0

    if-eqz v0, :cond_28

    sget-object v0, Lcom/android/internal/util/bg/GamesPropsUtils;->propsToChangeBS4:Ljava/util/Map;

    goto/16 :goto_b4

    :cond_28
    sget-object v0, Lcom/android/internal/util/bg/GamesPropsUtils;->packagesToChangeRealmeP3:[Ljava/lang/String;

    invoke-static {v0}, Ljava/util/Arrays;->asList([Ljava/lang/Object;)Ljava/util/List;

    move-result-object v0

    invoke-interface {v0, p0}, Ljava/util/List;->contains(Ljava/lang/Object;)Z

    move-result v0

    if-eqz v0, :cond_38

    sget-object v0, Lcom/android/internal/util/bg/GamesPropsUtils;->propsToChangeRealmeP3:Ljava/util/Map;

    goto/16 :goto_b4

    :cond_38
    sget-object v0, Lcom/android/internal/util/bg/GamesPropsUtils;->packagesToChangeIQ11:[Ljava/lang/String;

    invoke-static {v0}, Ljava/util/Arrays;->asList([Ljava/lang/Object;)Ljava/util/List;

    move-result-object v0

    invoke-interface {v0, p0}, Ljava/util/List;->contains(Ljava/lang/Object;)Z

    move-result v0

    if-eqz v0, :cond_48

    sget-object v0, Lcom/android/internal/util/bg/GamesPropsUtils;->propsToChangeIQ11:Ljava/util/Map;

    goto/16 :goto_b4

    :cond_48
    sget-object v0, Lcom/android/internal/util/bg/GamesPropsUtils;->packagesToChangeK80P:[Ljava/lang/String;

    invoke-static {v0}, Ljava/util/Arrays;->asList([Ljava/lang/Object;)Ljava/util/List;

    move-result-object v0

    invoke-interface {v0, p0}, Ljava/util/List;->contains(Ljava/lang/Object;)Z

    move-result v0

    if-eqz v0, :cond_58

    sget-object v0, Lcom/android/internal/util/bg/GamesPropsUtils;->propsToChangeK80P:Ljava/util/Map;

    goto/16 :goto_b4

    :cond_58
    sget-object v0, Lcom/android/internal/util/bg/GamesPropsUtils;->packagesToChangeMI13P:[Ljava/lang/String;

    invoke-static {v0}, Ljava/util/Arrays;->asList([Ljava/lang/Object;)Ljava/util/List;

    move-result-object v0

    invoke-interface {v0, p0}, Ljava/util/List;->contains(Ljava/lang/Object;)Z

    move-result v0

    if-eqz v0, :cond_68

    sget-object v0, Lcom/android/internal/util/bg/GamesPropsUtils;->propsToChangeMI13P:Ljava/util/Map;

    goto/16 :goto_b4

    :cond_68
    sget-object v0, Lcom/android/internal/util/bg/GamesPropsUtils;->packagesToChangeNX769J:[Ljava/lang/String;

    invoke-static {v0}, Ljava/util/Arrays;->asList([Ljava/lang/Object;)Ljava/util/List;

    move-result-object v0

    invoke-interface {v0, p0}, Ljava/util/List;->contains(Ljava/lang/Object;)Z

    move-result v0

    if-eqz v0, :cond_77

    sget-object v0, Lcom/android/internal/util/bg/GamesPropsUtils;->propsToChangeNX769J:Ljava/util/Map;

    goto :goto_b4

    :cond_77
    sget-object v0, Lcom/android/internal/util/bg/GamesPropsUtils;->packagesToChangeS24U:[Ljava/lang/String;

    invoke-static {v0}, Ljava/util/Arrays;->asList([Ljava/lang/Object;)Ljava/util/List;

    move-result-object v0

    invoke-interface {v0, p0}, Ljava/util/List;->contains(Ljava/lang/Object;)Z

    move-result v0

    if-eqz v0, :cond_86

    sget-object v0, Lcom/android/internal/util/bg/GamesPropsUtils;->propsToChangeS24U:Ljava/util/Map;

    goto :goto_b4

    :cond_86
    sget-object v0, Lcom/android/internal/util/bg/GamesPropsUtils;->packagesToChangeOP9P:[Ljava/lang/String;

    invoke-static {v0}, Ljava/util/Arrays;->asList([Ljava/lang/Object;)Ljava/util/List;

    move-result-object v0

    invoke-interface {v0, p0}, Ljava/util/List;->contains(Ljava/lang/Object;)Z

    move-result v0

    if-eqz v0, :cond_95

    sget-object v0, Lcom/android/internal/util/bg/GamesPropsUtils;->propsToChangeOP9P:Ljava/util/Map;

    goto :goto_b4

    :cond_95
    sget-object v0, Lcom/android/internal/util/bg/GamesPropsUtils;->packagesToChangeROG3:[Ljava/lang/String;

    invoke-static {v0}, Ljava/util/Arrays;->asList([Ljava/lang/Object;)Ljava/util/List;

    move-result-object v0

    invoke-interface {v0, p0}, Ljava/util/List;->contains(Ljava/lang/Object;)Z

    move-result v0

    if-eqz v0, :cond_a4

    sget-object v0, Lcom/android/internal/util/bg/GamesPropsUtils;->propsToChangeROG3:Ljava/util/Map;

    goto :goto_b4

    :cond_a4
    sget-object v0, Lcom/android/internal/util/bg/GamesPropsUtils;->packagesToChangeTB9707F:[Ljava/lang/String;

    invoke-static {v0}, Ljava/util/Arrays;->asList([Ljava/lang/Object;)Ljava/util/List;

    move-result-object v0

    invoke-interface {v0, p0}, Ljava/util/List;->contains(Ljava/lang/Object;)Z

    move-result v0

    if-eqz v0, :cond_b3

    sget-object v0, Lcom/android/internal/util/bg/GamesPropsUtils;->propsToChangeTB9707F:Ljava/util/Map;

    goto :goto_b4

    :cond_b3
    const/4 v0, 0x0

    :goto_b4
    if-eqz v0, :cond_d8

    invoke-interface {v0}, Ljava/util/Map;->entrySet()Ljava/util/Set;

    move-result-object p0

    invoke-interface {p0}, Ljava/util/Set;->iterator()Ljava/util/Iterator;

    move-result-object p0

    :goto_be
    invoke-interface {p0}, Ljava/util/Iterator;->hasNext()Z

    move-result v0

    if-eqz v0, :cond_d8

    invoke-interface {p0}, Ljava/util/Iterator;->next()Ljava/lang/Object;

    move-result-object v0

    check-cast v0, Ljava/util/Map$Entry;

    invoke-interface {v0}, Ljava/util/Map$Entry;->getKey()Ljava/lang/Object;

    move-result-object v1

    check-cast v1, Ljava/lang/String;

    invoke-interface {v0}, Ljava/util/Map$Entry;->getValue()Ljava/lang/Object;

    move-result-object v0

    invoke-static {v1, v0}, Lcom/android/internal/util/bg/GamesPropsUtils;->setPropValue(Ljava/lang/String;Ljava/lang/Object;)V

    goto :goto_be

    :cond_d8
    return-void

    :cond_d9
    :goto_d9
    return-void
.end method
