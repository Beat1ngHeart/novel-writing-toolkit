from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Inches, Pt

from build_qimao_new_submission import (
    CHAPTERS as BASE_CHAPTERS,
    add_body_paragraph,
    add_heading,
    add_meta_paragraph,
    add_run_font,
    cjk_count,
    set_cell_shading,
    set_cell_text,
    set_style_font,
)


TITLE = "全家逼我替死进诡校，我封神"
OUTPUT = "全家逼我替死进诡校_正文优化定稿.docx"


INTRO = """姜岁宁被亲生父母找回三个月，等来的团圆饭，是一份替死契。

假千金姜照雪抽中诡校录取名额，姜家舍不得她死，便把姜岁宁绑上餐桌，逼她改名、按手印、替姜照雪去归明书院。

那里没有毕业生，只有会吃人的校规。

不许迟到，不许顶嘴，不许空题。
听见家人喊名不能应，午夜镜子里的室友先睡。

所有人都以为姜岁宁会死在第一晚。

可她摸出外婆留下的旧红笔，在校规上批下第一行字：题干不清，逻辑不通，扣十分。

从此，诡老师被她扣到停职，食堂怪谈被她罚到整改，校长亲自下场也没能收走她的命。

七天后，全城直播升旗仪式。

姜家等着看她被献祭，假千金等着接收她的分数。

姜岁宁把替名契摊开，对着镜头笑了笑。

“这道题，该判作弊。”"""


UPLOAD_NOTES = {
    "作品类型": "幻想言情 / 诡异复苏 / 女强爽文",
    "流量钩子": "真假千金、全家替死、诡校规则怪谈、女主红笔批校规、火葬场反噬",
    "核心爽点": "别人被规则审判，女主审判规则；别人靠家族换命，女主把作弊者送回考场。",
    "正文策略": "每章一个外部危机，一个情绪打点，一个规则漏洞，一个章末追读钩子。",
}


def insert_after(text, marker, addition):
    if marker not in text:
        raise ValueError(f"marker not found: {marker[:30]}")
    return text.replace(marker, marker + "\n\n" + addition, 1)


def strengthen_second_pass(title, text):
    if title.startswith("第一章"):
        return insert_after(
            text,
            "姜岁宁把她脸上的答案看得清清楚楚。",
            """姜照雪却在这时候走近一步，轻轻握住姜太太的肩。

“姐姐，你要怪就怪我。”她声音很小，足够让所有人听见，“我已经和爸妈说了很多次，我愿意自己去。可他们说，我身体不好，去了只会拖累学校。你比我厉害，老师也都夸你聪明。”

这话说得漂亮。

把自己说成善良，把父母说成无奈，把姜岁宁推成天生该顶上去的强者。

姜岁宁看着她发红的眼角，忽然觉得这位假千金比姜家夫妇更适合归明书院。

她太会答题了。

可惜答案脏。""",
        )
    if title.startswith("第二章"):
        return insert_after(
            text,
            "比姜家讲理。",
            """她把这条代价记在心里。

三分钟体温、三小时睡眠，都还承受得起。若有一天代价变成记忆、寿命，甚至外婆留给她的某个声音，她也必须先想清楚再落笔。

勇敢不等于莽撞。

她带过那么多学生，最知道会做题的人从来不急着写满卷子。先读题，再下笔。笔落下去，就要担得起后果。""",
        )
    if title.startswith("第三章"):
        return insert_after(
            text,
            "角落里，周嘉第一个抬起手，用袖子狠狠擦掉眼泪。",
            """第二个抬头的是林穗。

她脸上的巴掌印还肿着，眼神却一点点亮起来。她没有说谢谢，只把那只掉了纽扣眼的布兔放到桌上，像把自己藏了很久的胆子也放出来一点。

礼堂里仍旧没有掌声。

可沉默变了。

刚才的沉默是等死，现在的沉默像一群人同时屏住呼吸，等着看这所学校第一次被学生判错。""",
        )
    if title.startswith("第四章"):
        return insert_after(
            text,
            "她只是太清楚，一旦把刀递给规则，下一次规则就会把刀架回她脖子上。",
            """许明妍听见这句话，脸色比镜中人还白。

她大概第一次发现，自己刚才那点自私早被姜岁宁看穿了。看穿之后，姜岁宁仍旧把她从镜子前拽回来。

这种不计较比讽刺更难受。

许明妍咬着牙，忽然抓起床头那只金属发夹，朝镜中人的手背狠狠扎下去。

“我赔你杯子。”她声音发颤，“还有镜子。”""",
        )
    if title.startswith("第五章"):
        return insert_after(
            text,
            "因为归明书院可以吃掉不听话的学生，却不能在众目睽睽之下承认作弊合理。",
            """高年级席位里，有人慢慢坐直。

他们见过很多新生发疯、哭喊、求饶，也见过刺头第一天逞强，第二天就被挂上优秀毕业生墙。可把学校规则当堂拆成证据链的，姜岁宁是第一个。

白老师也意识到这一点。

她的复仇课已经从“惩罚姜岁宁”变成“阻止更多学生听懂姜岁宁”。一旦学生听懂，服从课就塌了一半。""",
        )
    if title.startswith("第六章"):
        return insert_after(
            text,
            "碎了，才看得见里面腐烂的东西。",
            """屏幕里姜太太的眼泪掉得更凶。

姜岁宁从前也会被这种眼泪刺痛。她没有母亲太久，久到别人递来一点温柔，她都要先想想自己配不配接。

可在归明书院，温柔也会变成刀鞘。

刀藏得越深，拔出来越疼。

她看着屏幕，一字一句补完：“我不该感恩一场交易，不该感谢一次谋杀，更不该为了你们的体面，把自己的命交出去。”""",
        )
    if title.startswith("第七章"):
        return insert_after(
            text,
            "她要做的，是先把门踹开。",
            """门外会不会有路，没人知道。

可只要门还关着，里面的人就只能互相证明谁更值得被爱。姜岁宁不想再证明了。

她把林穗撕碎的卡片捡起一角，压在自己的联系卡下面。

那一角沾着血，像一枚很小的旗。

从这一刻起，她不再只是为了自己活。她要把这些被家里、学校、规则共同判了死刑的人，一个个从错题本里捞出来。""",
        )
    if title.startswith("第八章"):
        return insert_after(
            text,
            "这座学校连死去的作业都不肯放过学生。",
            """姜岁宁抬手按住最前面一本作业。

封皮上写着“检讨书”，翻开却全是同一句话：我愿意成为合格的人。

每一行笔迹都不同，有的稚嫩，有的潦草，有的最后几笔拖出血痕。它们被迫写同一个答案，写到自己也相信答案是真的。

姜岁宁把作业本合上。

“谢无妄，”她问，“如果我把这些检讨全判无效，会怎样？”

他看着她，眼底终于有了点光：“图书馆会塌一角。”

“那挺好。”她说，“采光差，早该拆。”""",
        )
    if title.startswith("第九章"):
        return insert_after(
            text,
            "可这份乱，比姜家精心摆出的团圆饭真实一万倍。",
            """校长脸上的笑意一点点淡下去。

他设计点名夜，是为了让学生明白自己永远逃不出家人的声音。可他没料到，姜岁宁的来处不只姜家。

她有县城老旧办公室里的粉笔灰，有学生塞进讲桌的润喉糖，有外婆半夜给她留的一盏灯。

那些东西都不昂贵，甚至寒酸。

可它们一同站出来时，姜家的豪宅忽然显得空得可笑。""",
        )
    if title.startswith("第十章"):
        return insert_after(
            text,
            "所以从现在起，她不拖了。",
            """校长似乎也察觉到她的决心，语气终于带了寒意。

“姜岁宁，你救不了所有人。”

“我知道。”她说。

她当然知道。她只是个临聘老师，做不了神仙，也当不了救世主。她会怕，会困，会疼，红笔每批一次都要从她身上拿走东西。

可她也知道，救不了所有人，不代表眼前这个就可以不救。

这道题，她先做眼前分。""",
        )
    return text


def strengthen_final_pass(title, text):
    if title.startswith("第一章"):
        return insert_after(
            text,
            "可惜答案脏。",
            """姜岁宁低头看自己的拇指。

印泥已经渗进指纹里，红得像洗不掉的血。她知道，从这一刻起，姜家会把所有后果都推到她身上。她若死，是她命薄；她若活，是她欠姜照雪。

他们连她的死法都安排好了。

偏偏姜岁宁这个人，最不爱按安排走。""",
        )
    if title.startswith("第二章"):
        return insert_after(
            text,
            "笔落下去，就要担得起后果。",
            """车厢后排传来很轻的抽泣。

一个穿校服的女孩低着头，反复摸自己的口袋。姜岁宁看见她口袋里露出半张照片，照片上还有个小男孩。女孩察觉她的视线，慌忙把照片塞回去。

“我弟弟也抽到过通知书。”女孩哑声说，“后来我爸妈说，我比他大，应该让着他。”

姜岁宁没说安慰话。

这辆车上，每个人都有一张被家里递来的替死卷。""",
        )
    if title.startswith("第三章"):
        return insert_after(
            text,
            "刚才的沉默是等死，现在的沉默像一群人同时屏住呼吸，等着看这所学校第一次被学生判错。",
            """白老师的裙摆开始渗水。

她退回讲台后，嘴里还在念“教师权威不可侵犯”。可礼堂顶上的灯已经不听她的了，一盏接一盏亮起来，把那些藏在后排看热闹的高年级生也照得清清楚楚。

姜岁宁知道，这一局还没赢透。

她只是让大家看见，老师也会出错。""",
        )
    if title.startswith("第四章"):
        return insert_after(
            text,
            "“我赔你杯子。”她声音发颤，“还有镜子。”",
            """姜岁宁侧头看她。

许明妍的眼圈红了，仍旧强撑着凶巴巴的表情。她大概不会道歉，也暂时学不会信任别人，可她终于做了一件没用钱衡量的事。

这比一句漂亮话难得。

镜中人嘶叫得更厉害。它最恨的，正是猎物开始互相搭手。""",
        )
    if title.startswith("第五章"):
        return insert_after(
            text,
            "一旦学生听懂，服从课就塌了一半。",
            """姜照雪也听懂了。

她终于不哭了，指尖悄悄攥住裙摆，像要把那点恨揉进布料里。姜岁宁看见了。

很好。

哭戏演不下去，才会露出真题。姜照雪越急，替名契背后的利益线就越容易被拖出来。""",
        )
    if title.startswith("第六章"):
        return insert_after(
            text,
            "把自己的命交出去。”",
            """这句话落地，电视屏幕边缘冒出黑烟。

校方显然不喜欢学生把话说得太明白。模糊的痛苦最好操控，清楚的罪名却会变成证据。

食堂里那些原本低着头吃饭的人，一个接一个停下筷子。

他们也在听。

听一个人怎样把“我不该死”说出口。""",
        )
    if title.startswith("第七章"):
        return insert_after(
            text,
            "她要把这些被家里、学校、规则共同判了死刑的人，一个个从错题本里捞出来。",
            """黑榜上的“无家可归”四个字开始褪色。

它没有消失，只是被红笔强行压住。姜岁宁明白，这代表她暂时挡住了一次判定，却没有彻底拆掉这条规则。

这也够了。

临时的喘息，对快要溺死的人来说，就是下一次抬头的机会。""",
        )
    if title.startswith("第八章"):
        return insert_after(
            text,
            "“那挺好。”她说，“采光差，早该拆。”",
            """谢无妄看着她，忽然问：“你外婆以前也这样说话。”

姜岁宁动作一顿。

“她说什么？”

“她说，旧楼不透风，就把墙敲了。敲不开，就先开一扇窗。”

那一瞬间，姜岁宁几乎能想象年轻时的外婆站在这排档案柜前，也是这样握着红笔，明知会疼，还是要往下批。""",
        )
    if title.startswith("第九章"):
        return insert_after(
            text,
            "姜家的豪宅忽然显得空得可笑。",
            """校长抬手，铜铃里的舌头疯狂晃动。

“肃静。”

没有人立刻安静。

这种迟缓很小，却足够致命。归明书院靠命令维持三十年，第一次发现命令落下去，下面的人没有马上跪。

姜岁宁听见身后有人吸气。

那声音像一根很细的火柴，擦亮了。""",
        )
    if title.startswith("第十章"):
        return insert_after(
            text,
            "这道题，她先做眼前分。",
            """暗门里那点红光忽明忽暗。

有声音从里面传出来，苍老、稚嫩、嘶哑，像无数学生同时翻开试卷。

“错了。”

“我没有错。”

“老师，再给我一次机会。”

姜岁宁握紧红笔。

她终于明白，旧校规室里关着的也许不只是怪物。那里还关着这些年所有被判错的人。""",
        )
    return text


def polish_chapters():
    chapters = []
    for title, text in BASE_CHAPTERS:
        text = text.replace("全家卖我进诡校，我封神", TITLE)
        if title.startswith("第一章"):
            text = insert_after(
                text,
                "替名契。",
                """这三个字像一块冷铁，压在满桌热菜上。

姜岁宁以前给学生讲作文，总说标题里藏着出题人的心。现在她看着这份契，忽然明白姜家的题目有多直白。

他们认回她，并非为了团圆。

他们要给姜照雪找一个能死的名字。

墙上的挂钟停在十一点五十九分，秒针还在细细发抖。姜岁宁记得归明书院录取通知书出现的那天，姜家所有人都像被抽了魂。姜照雪哭到晕倒，姜太太抱着她喊宝贝，姜怀礼在书房打了一夜电话。

第二天，他们开始对姜岁宁好。

给她买衣服，给外婆换病房，让她坐在主桌吃饭。那种好太急、太亮，像屠刀落下前特意擦过一遍。""",
            )
            text = insert_after(
                text,
                "她最讨厌别人替她下结论。",
                """姜太太还在哭：“岁宁，你别恨妈妈。妈妈也是没办法，照雪从小在我身边长大，我真的舍不得她……”

“那你舍得我？”姜岁宁问。

姜太太的哭声断了一拍。

这一拍，已经够了。

姜岁宁把她脸上的答案看得清清楚楚。""",
            )
        elif title.startswith("第二章"):
            text = insert_after(
                text,
                "安静得像一篇作文里被删掉的句子。",
                """她曾经很想成为这栋房子里的一句正文。

哪怕只是很短的一句，“这是我们的女儿”。可三个月下来，她终于承认，姜家的正文早写满了。她只是页脚处那行可以随手改掉的注释，碍眼时擦掉，缺人时补上。

车门开着，冷雾往外滚。

姜岁宁收回视线。既然他们把她送进题里，她就把题做完。""",
            )
            text = insert_after(
                text,
                "它给她一把刀，也会从她身上取走磨刀的代价。",
                """她终于懂得外婆为什么反复说“别乱批”。

这支笔只认错题，不认委屈。委屈再大，找不到漏洞，就只能自己咽下去。漏洞找对了，它也不会白白替你撑腰，代价会一笔一笔记在身上。

姜岁宁把发僵的手指蜷了蜷。

很好。

至少它讲规则。

比姜家讲理。""",
            )
        elif title.startswith("第三章"):
            text = insert_after(
                text,
                "灰落在她鞋尖，像一句没说完的求救。",
                """姜岁宁蹲下身，把那点灰拢到指腹。

灰里有极淡的墨味。她看见一闪而过的画面：一个男生跪在升旗台前，反复背“我错了，我以后听话”，背到舌头磨烂，台上老师仍旧笑眯眯问，知道自己哪里错了吗？

画面散开。

姜岁宁站起来，眼神比刚才冷了些。归明书院所谓合格，原来是把活人磨成石像，再夸他们站得端正。""",
            )
            text = insert_after(
                text,
                "她一倒，白老师会把“反抗无效”写进每个学生脑子里。",
                """白老师显然也看出她撑得辛苦。

“姜照雪同学，”她贴着讲台，声音又轻又黏，“逞强的孩子最容易死。你看，你救了他们，他们连一句谢谢都不敢大声说。值得吗？”

礼堂里有人低下头。

姜岁宁笑了笑。

“值不值得，是我的题。”她抬起红笔，把断成两半的教师证推回去，“你没资格阅卷。”

角落里，周嘉第一个抬起手，用袖子狠狠擦掉眼泪。""",
            )
        elif title.startswith("第四章"):
            text = insert_after(
                text,
                "四零四住四个人。",
                """门牌号上的第一个“四”颜色很新，第二个“四”却像被火燎过。

林穗说：“我听车上那个高年级生讲过，宿舍楼没有一零一，也没有二零二，所有空房间最后都会变成四零四。”

许明妍嗤了一声，手却把护腕拉得更低。

阿桥站在门口没动。她抱着写字板，板面上原本干干净净，这会儿自己渗出一行水痕：别照镜子。

姜岁宁看了她一眼。

这个不能说话的小姑娘，显然比她们更早知道寝室规则。""",
            )
            text = insert_after(
                text,
                "“我救谁，”她说，“轮不到你替我打分。”",
                """镜中人怔住。

它大概没见过这种人。归明书院最擅长挑拨，告诉受害者彼此都是拖累，告诉濒死的人只要推出同伴就能活。可姜岁宁偏偏不接这道题。

她天生也有怨气。

她只是太清楚，一旦把刀递给规则，下一次规则就会把刀架回她脖子上。""",
            )
        elif title.startswith("第五章"):
            text = insert_after(
                text,
                "她的傲气像一件披在身上的雨衣，外面看着挺括，里面早被冷汗浸透。",
                """姜岁宁没有拆穿她。

人被吓到极处，总要抓点东西撑面子。周嘉抓哭，林穗抓沉默，许明妍抓钱。只要别把别人推出去，这点虚张声势不算大错。

归明书院真正可怕的地方，是它会把每个人手里那点遮羞布撕开，再逼他们用同伴的血补上。""",
            )
            text = insert_after(
                text,
                "“今天这节课，我们讲替名契的受益人责任。”",
                """教室里所有目光都落到姜照雪身上。

姜照雪的脸白得近乎透明。她下意识去看校务处工作人员，可那两张没有表情的脸只是低头记录，笔尖在纸上沙沙作响。

白老师的笑意也淡了。

她本来想把姜岁宁按回“女儿”和“姐姐”的位置上，让她当众低头。可姜岁宁偏偏把情感题改成了责任题。

这就麻烦了。

因为归明书院可以吃掉不听话的学生，却不能在众目睽睽之下承认作弊合理。""",
            )
        elif title.startswith("第六章"):
            text = insert_after(
                text,
                "归明书院从不急着杀人，它更喜欢让人亲手选出牺牲品，再把罪感做成下一堂课的教材。",
                """姜岁宁扫过食堂。

每张桌上的人都在互相打量。胖的、瘦的、沉默的、穿得便宜的、看起来没人撑腰的，最先被目光挑出来。刀还没落下，猎物已经被同类圈好了。

她忽然想起县中食堂。学生们抢最后一份糖醋里脊时也吵，可吵完会分着吃。少年人的恶意不该被训练成求生本能。

这座学校最该整改的，远远不止食堂卫生。

是它把人饿成了互害的样子。""",
            )
            text = insert_after(
                text,
                "“白老师刚问我该不该感恩。”她看着屏幕，“现在我给答案。”",
                """她知道这句话说出口，会彻底撕破姜家的体面。

从前她还顾及过。顾及外婆手术费，顾及血缘，顾及自己是否太尖锐、太不讨喜。可此刻她看着一食堂被逼到投同学的孩子，忽然觉得有些体面本来就该碎。

碎了，才看得见里面腐烂的东西。""",
            )
        elif title.startswith("第七章"):
            text = insert_after(
                text,
                "林穗低头扒饭，眼泪砸进饭盒。",
                """她吃得很急，像怕这顿普通饭菜也被谁抢走。

姜岁宁没有劝她慢点。人在终于能说“不该”的时候，先把饭吃进肚子里，比什么安慰都实在。

周嘉把自己饭盒里的半块番茄夹给林穗，又怕她不要，低着头小声说：“我以前也觉得，别人骂我，是我真的差。刚才听你说不该，我好像也没那么想死了。”

林穗握筷子的手停住，眼泪掉得更凶。""",
            )
            text = insert_after(
                text,
                "归明书院最怕的，从来不止一个人不听话。它怕的是有人第一个站起来，后面的人发现天没有塌。",
                """食堂里陆续响起撕纸声。

一声，两声，后来连成一片。

有人敢，也有人把卡片抱在怀里，哭着等家里回信。姜岁宁没有催他们。人从笼子里往外走，本来就有人快，有人慢。

她要做的，是先把门踹开。""",
            )
        elif title.startswith("第八章"):
            text = insert_after(
                text,
                "更像一页被人撕下来、夹在书里很多年的旧答案。",
                """他看姜岁宁的眼神也很奇怪。

没有白老师那种贪婪，没有校长那种审视，更没有姜家人惯用的估量。他像在看一场迟到很久的雨，明知道淋湿会冷，还是忍不住站到檐下。

“你不怕我？”姜岁宁问。

谢无妄合上登记册：“怕。”

“没看出来。”

“怕你死太快。”他说，“我等第二支红笔，等了七年。”""",
            )
            text = insert_after(
                text,
                "“快点。”他说，“旧档案会喊老师。”",
                """话音刚落，走廊尽头的铃铛响了一下。

那声铃并非上课铃，倒像有人拿指甲敲玻璃。

谢无妄的脸色沉下去：“档案馆醒了。”

一排柜门同时开了一条缝，里面伸出无数发黄的作业本。作业本翻动着，露出同一句批语：态度恶劣，建议重读。

姜岁宁看得眉心一跳。

这座学校连死去的作业都不肯放过学生。""",
            )
        elif title.startswith("第九章"):
            text = insert_after(
                text,
                "那张脸喊你小名，知道你小时候怕黑，知道哪一句话能把你打回六岁。",
                """屏幕亮起后，有个男生几乎立刻跪下。

他父亲只说了一句“别给家里丢人”，他就开始磕头，额头撞在石砖上，很快见了血。校长满意地看着，像在欣赏一株终于弯下来的花。

姜岁宁忽然明白，归明书院不需要每个家长都恶毒。

它只需要他们习惯把孩子当成自己的所有物。

爱也好，恨也好，只要这根绳子还拴着，学校就能顺着绳子把人拖回去。""",
            )
            text = insert_after(
                text,
                "原来有人记得她。",
                """她教过的学生也挤进镜头。

有个男孩举着皱巴巴的作文纸，喊得破音：“姜老师，你说过错题订正就能再拿分！你也要回来订正我们啊！”

旁边女生把他推开，眼睛通红：“老师，我们给你留了讲台。”

镜头很乱，声音也乱。

可这份乱，比姜家精心摆出的团圆饭真实一万倍。""",
            )
        elif title.startswith("第十章"):
            text = insert_after(
                text,
                "这个学校每一份荣誉背后，都埋着一个没有收干净的人。",
                """谢无妄没有躲开她的目光。

“别同情我。”他说。

“没空。”姜岁宁把名单翻回第一页，“我只是在算账。”

他愣了下，低低笑了。

校长却笑不出来。那份名单被翻开的瞬间，他的影子往后缩了一寸。归明书院最怕旧账见光。因为见了光，荣誉就会变回尸骨，奖状就会变回认罪书。""",
            )
            text = insert_after(
                text,
                "很多事拖一拖就会输。",
                """姜岁宁也曾拖过。

拖着不问姜家为什么只在姜照雪不在时才喊她吃饭，拖着不问姜太太为什么每次牵她的手都先看姜照雪，拖着不问姜怀礼为什么把她的户口资料锁进保险柜。

拖到最后，她被绑在餐桌上，才发现沉默也会被别人当成同意。

所以从现在起，她不拖了。""",
            )
        text = strengthen_second_pass(title, text)
        text = strengthen_final_pass(title, text)
        chapters.append((title, text))
    return chapters


FINAL_CHAPTERS = polish_chapters()


def build_docx():
    doc = Document()
    section = doc.sections[0]
    section.page_width = Inches(8.5)
    section.page_height = Inches(11)
    section.top_margin = Inches(0.85)
    section.bottom_margin = Inches(0.85)
    section.left_margin = Inches(0.9)
    section.right_margin = Inches(0.9)

    styles = doc.styles
    set_style_font(styles["Normal"], "Songti SC", 11)
    styles["Normal"].paragraph_format.line_spacing = 1.15
    styles["Normal"].paragraph_format.space_after = Pt(8)
    if "Body" not in styles:
        body = styles.add_style("Body", 1)
    else:
        body = styles["Body"]
    set_style_font(body, "Songti SC", 11)
    body.paragraph_format.line_spacing = 1.35
    body.paragraph_format.space_after = Pt(6)
    for name, size, color in [
        ("Heading 1", 18, "000000"),
        ("Heading 2", 15, "000000"),
        ("Heading 3", 12, "434343"),
    ]:
        set_style_font(styles[name], "Songti SC", size, color=color, bold=True)
        styles[name].paragraph_format.space_before = Pt(12)
        styles[name].paragraph_format.space_after = Pt(6)

    title_p = doc.add_paragraph()
    title_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title_p.paragraph_format.space_before = Pt(72)
    title_p.paragraph_format.space_after = Pt(10)
    add_run_font(title_p, TITLE, 24, bold=True)

    sub = doc.add_paragraph()
    sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_run_font(sub, "七猫女频诡异复苏｜正文优化定稿", 12, color="555555")

    hook = doc.add_paragraph()
    hook.alignment = WD_ALIGN_PARAGRAPH.CENTER
    hook.paragraph_format.space_before = Pt(18)
    add_run_font(hook, "全家替死局开篇，女主红笔批校规反杀。", 11, bold=True, color="1F4D78")

    doc.add_page_break()
    add_heading(doc, "上传信息", 1)
    for key, value in UPLOAD_NOTES.items():
        add_meta_paragraph(doc, key, value)

    add_heading(doc, "作品简介", 1)
    for para in INTRO.split("\n\n"):
        add_body_paragraph(doc, para)

    doc.add_page_break()
    add_heading(doc, "正文", 1)
    total = 0
    for idx, (chapter_title, chapter_text) in enumerate(FINAL_CHAPTERS, start=1):
        if idx > 1:
            doc.add_page_break()
        add_heading(doc, chapter_title, 2)
        for para in chapter_text.split("\n\n"):
            add_body_paragraph(doc, para)
        total += cjk_count(chapter_text)

    doc.add_page_break()
    add_heading(doc, "附：章节字数统计", 1)
    table = doc.add_table(rows=1, cols=3)
    table.autofit = True
    hdr = table.rows[0].cells
    for cell, text in zip(hdr, ["章节", "正文中文字符数", "章末钩子"]):
        set_cell_shading(cell, "F2F4F7")
        set_cell_text(cell, text, bold=True)
    hooks = [
        "校车售票员确认她是替考者。",
        "新生守则背后挂满“已毕业”学生证。",
        "谢无妄提醒：书院不收活着的状元。",
        "白老师申请公开复仇课。",
        "姜岁宁把姜照雪定为作弊样本。",
        "她当众否定亲情审判。",
        "姜家医院缴费造假曝光。",
        "外婆曾是书院旁听教师。",
        "升旗台暗门露出外婆献祭名单。",
        "女主成立错题班，进入下一卷。",
    ]
    for (title, text), hook_text in zip(FINAL_CHAPTERS, hooks):
        row = table.add_row().cells
        set_cell_text(row[0], title)
        set_cell_text(row[1], str(cjk_count(text)))
        set_cell_text(row[2], hook_text)
    add_meta_paragraph(doc, "正文合计中文字符数", str(total))
    add_meta_paragraph(doc, "标题字数", f"{len(TITLE.replace('，', ''))}（不含逗号，低于18字限制）")

    doc.save(OUTPUT)
    return total


if __name__ == "__main__":
    total = build_docx()
    print(OUTPUT)
    print("chapters:", len(FINAL_CHAPTERS))
    print("total_cjk:", total)
    for title, text in FINAL_CHAPTERS:
        print(title, cjk_count(text))
