"""Make the figures and audit workbook from the two experiment directories."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from x_paper import OUT

PREV = OUT.parent/"x_control"
NAVY, TEAL, RED, BLUE = "#163752", "#087C73", "#B64A29", "#5075A1"
plt.style.use("default")
plt.rcParams.update({"axes.spines.top":False,"axes.spines.right":False,"axes.spines.left":False,
                     "axes.edgecolor":"#c8d5da","axes.labelcolor":NAVY,"text.color":NAVY,
                     "xtick.color":NAVY,"ytick.color":NAVY,"font.size":11,
                     "axes.titleweight":"bold","axes.titlelocation":"left","axes.titlepad":14})


def export(fig, axes, name):
    for ax in axes:
        ax.set_axisbelow(True)
        ax.grid(axis="y",color="#dce5ea",lw=.7)
        ax.tick_params(length=0,pad=6)
    fig.tight_layout(pad=1.25,w_pad=2.3)
    fig.savefig(OUT/f"{name}.png",dpi=200,facecolor="white")
    plt.close(fig)


def figures():
    d = pd.read_csv(OUT/"X1_signs.csv")
    fig, axes = plt.subplots(1,2,figsize=(11.5,3.9))
    x = np.arange(6)
    for i,(key, label, color) in enumerate([("depth_negative","Độ sâu (−)",TEAL),
                                             ("variance_positive","Phương sai (+)",RED)]):
        axes[0].bar(x+.38*i,100*d[key]/d.usable,.36,label=label,color=color)
    axes[0].set(xticks=x+.19,xticklabels=d.rule,ylim=(0,116),yticks=[0,25,50,75,100],
                title="Tỷ lệ hệ số đúng hướng dự kiến (%)")
    axes[0].legend(frameon=False,ncol=2,loc="upper center",fontsize=10)
    l = pd.read_csv(OUT/"X1.csv").query("model=='A1' and horizon==60")
    bars=axes[1].bar(l.rule,100*l.prevalence,color=[NAVY]+[BLUE]*5,width=.57)
    axes[1].bar_label(bars,labels=[f"{v:.2%}".replace(".",",") for v in l.prevalence],padding=5,fontsize=10)
    axes[1].set(ylim=(0,8.5),title="Tỷ lệ giây có nhãn đỉnh ở mốc 60 s (%)")
    export(fig,axes,"labels")

    d = pd.read_csv(OUT/"X2.csv")
    fig, axes = plt.subplots(1,2,figsize=(11.5,4.1))
    for tag,col,marker in [("A0",BLUE,"s"),("A1",RED,"o"),("A4",TEAL,"D"),("B5",NAVY,"+")]:
        grp=d[d.model==tag]
        axes[0].plot(grp.horizon,grp.auc,label=tag,marker=marker,color=col,ms=6,
                     lw=2 if tag!="B5" else 1,ls="-" if tag!="B5" else "--")
    axes[0].set(title="Khả năng phân biệt theo mốc dự báo",xlabel="Thời gian dự báo trước (giây)",
                xticks=[15,60,120,180,240,300],ylabel="ROC-AUC",ylim=(.47,.95))
    axes[0].legend(frameon=False,ncol=4,fontsize=9,loc="upper right")
    axes[0].axhline(.5,ls=":",color=NAVY)
    b = pd.read_csv(OUT/"paired_auc.csv").query("rule=='L0'")
    for i,(h,g) in enumerate(b.groupby("horizon")):
        vals = g.B5_minus_A4
        axes[1].vlines(i,vals.min(),vals.max(),color="#8db4bc",lw=2)
        axes[1].scatter(i,vals.mean(),color=TEAL,s=43,zorder=4)
    axes[1].axhline(0,color=NAVY,lw=1)
    axes[1].set(xticks=np.arange(9),xticklabels=sorted(b.horizon.unique()),
                title="B5 trừ A4 · trung bình và khoảng min–max",
                xlabel="Thời gian dự báo trước (giây)",ylabel="Chênh lệch AUC")
    export(fig,axes,"horizons")

    t = pd.read_csv(OUT/"X5.csv").query('model=="A4" and mode in ["D1","D2","D3","D4"]')
    fig, axes = plt.subplots(1,2,figsize=(11.5,4))
    for h,col,m in [(60,TEAL,"o"),(120,RED,"s")]:
        g=t[t.horizon==h]
        axes[0].scatter(g["mode"],g.auc,label=f"{h} giây",color=col,marker=m,s=68)
        for j,v in enumerate(g.auc):
            axes[0].text(j,v+.012,f"{v:.3f}".replace(".",","),ha="center",fontsize=10)
    axes[0].set(title="AUC của A4 khi chuyển sang South Fork",ylim=(.58,.88),xlim=(-.45,3.45))
    axes[0].legend(frameon=False,ncol=2,loc="lower left")
    s = pd.read_csv(OUT/"X7.csv").query("model=='A4'").groupby("scenario").auc.mean()
    order = ["clean","noise_20","drop_10","gap_30","delay_20","speed_10","stuck"]
    bars=axes[1].bar(range(len(order)),s.loc[order],color=[TEAL]+[BLUE]*5+[RED])
    axes[1].set(xticks=range(len(order)),xticklabels=["Gốc","Nhiễu\n20%","Mất\n10%","Mất\n30 s","Trễ\n20 s","Tốc độ\n+10%","Kẹt"],
                ylim=(0,.91),title="AUC của A4 khi tín hiệu suy giảm")
    axes[1].bar_label(bars,labels=[f"{v:.3f}".replace(".",",") for v in s.loc[order]],padding=4,fontsize=9)
    export(fig,axes,"transfer_faults")


def workbook():
    sheets = {}
    for root,names in [(PREV,"R0 X0 X0_full X3 X3_means X4 SOIL_MEANS X6"),
                       (OUT,"public_cables public_totals X1 X1_by_campaign X1_signs X2 X2_by_campaign X5 X7 X7_by_campaign paired_means paired_auc signs_by_cable")]:
        for name in names.split():
            sheets[name]=pd.read_csv(root/f"{name}.csv")
    for root,prefix in [(PREV,"alarm"),(OUT,"paper"),(OUT,"stress"),(OUT,"transfer")]:
        sheets[prefix+"_detail"]=pd.concat([pd.read_csv(f) for f in sorted(root.glob(prefix+"_*.csv"))])
    guide = [
        ("Nguồn","Chỉ public_cables và public_totals là dữ liệu thời gian từ phụ lục. Các chỉ số ML dùng mô phỏng."),
        ("R0, X0, X3, X4, X6","Đợt 1. X0_full dùng cả hai chiến dịch. X3 dùng 10 seed. X4 và X6 dùng 3 seed."),
        ("X1, X2","Đợt 2. Mỗi trung bình chung dùng 18 cặp cáp–seed. L0 là luật gốc. X1 và X2 dùng chung L0 ở 60, 120 s."),
        ("X1_signs","Đếm hệ số từng cáp Kaskasi tại t. Mỗi luật có 126 cặp cáp–seed trước khi bỏ trường hợp một lớp."),
        ("X5","Chuyển giao sang cáp South Fork 3–11. D1 và D2 dùng chung mô hình. D3_H là trọng số bán rã theo số cáp."),
        ("X7","Lỗi tín hiệu chỉ khi kiểm tra, dùng lại mô hình. delta_auc = AUC lỗi trừ AUC gốc."),
        ("Chi tiết","Các trang *_detail có từng lượt. fit_seconds lặp khi dùng chung mô hình, không cộng trực tiếp."),
        ("auc, ap","ROC-AUC và Average Precision. Giá trị lớn hơn cho thấy xếp hạng tốt hơn trong cùng điều kiện."),
        ("fpr80, fpr_at_recall","FPR đọc trên ROC tại recall 0,8. Khác FPR vận hành tại ngưỡng đã hiệu chỉnh từ cáp trước."),
        ("recall, fpr","Chỉ số từng giây trước bộ lọc. Các tỷ lệ lưu từ 0 đến 1."),
        ("event_recall, fa_h","Tỷ lệ báo trước sự kiện và số đợt sai mỗi giờ sau lọc. X6 thay đổi bộ lọc. X1/X2/X5/X7 dùng 6/10."),
        ("warn30 … warn180","Tỷ lệ trên tổng sự kiện được báo trước ít nhất số giây tương ứng. Ô trống nếu vượt horizon."),
        ("Lưu ý","R0 còn có các cột ev_, deb_ dùng cửa sổ rộng của nhóm trước. Đọc báo cáo trước khi đối chiếu."),
    ]
    with pd.ExcelWriter(OUT/"Study.xlsx",engine="xlsxwriter",engine_kwargs={"options":{"strings_to_formulas":False,"strings_to_urls":False}}) as w:
        header=w.book.add_format({"bg_color":NAVY,"font_color":"white","bold":True,"valign":"vcenter"})
        number=w.book.add_format({"num_format":"0.00000"})
        wrap=w.book.add_format({"text_wrap":True,"valign":"vcenter"})
        for name,d in [("Hướng dẫn",pd.DataFrame(guide,columns=["Mục","Cách đọc"])),*sheets.items()]:
            d.to_excel(w,sheet_name=name,index=False)
            sh=w.sheets[name]
            sh.freeze_panes(1,1)
            sh.set_row(0,26)
            sh.set_tab_color(TEAL if name.startswith("X") else BLUE)
            if name=="Hướng dẫn":
                for row in range(1,len(d)+1):
                    sh.set_row(row,37)
            else:
                sh.autofilter(0,0,len(d),len(d.columns)-1)
            for i,col in enumerate(d.columns):
                sh.write(0,i,col,header)
                if name=="Hướng dẫn":
                    sh.set_column(i,i,31 if i==0 else 100,wrap)
                else:
                    width= max(15,len(col)+3, min(43,d[col].astype(str).str.len().max()+1))
                    sh.set_column(i,i,width,number if d[col].dtype.kind=="f" else None)


if __name__=="__main__":
    figures()
    workbook()
