# encoding: utf8

import pandas as pd
import pyecharts.options as opts
from pyecharts.charts import Bar, Line, Pie, Page, Tab
from pyecharts.globals import ThemeType

df = pd.read_excel('./贝壳租客数据汇总-1号线.xlsx')
df['行政区'] = df['区域'].str.split('-').str[0]
df['路段'] = df['区域'].str.split('-').str[1]
df['小区'] = df['区域'].str.split('-').str[2]
df['面积'] = df['面积'].str.replace('㎡', '').astype(float)
group_data = df.groupby('行政区')
pie1 = Pie(init_opts=opts.InitOpts(theme=ThemeType.MACARONS)).add("房源分布", data_pair=list(
    zip(group_data['行政区'].count().index.tolist(), group_data['行政区'].count().values.tolist())))

group_data = df.groupby(['路段'])
group_data = group_data.agg({'路段': ['count'], '租金': ['sum'], '面积': ['sum']})
group_data['均价'] = round(group_data['租金'] / group_data['面积'], 2)
group_data = group_data.sort_values('均价', ascending=False)
x = group_data['路段'].index.tolist()
bar1 = (Bar(init_opts=opts.InitOpts(theme=ThemeType.MACARONS)).add_xaxis(x).add_yaxis("路段", group_data['路段']['count'].values.tolist(), yaxis_index=0)
        # .set_series_opts(label_opts=opts.LabelOpts(position="right"))
        .extend_axis(
        yaxis=opts.AxisOpts(
            type_="value",
            name="均价",
            min_=0,
            max_=300,
            position="right",
            axislabel_opts=opts.LabelOpts(formatter="{value} 元/平米"),
            axisline_opts=opts.AxisLineOpts(
                # linestyle_opts=opts.LineStyleOpts(color="#7048e8")
            ),

        )
)
    .set_global_opts(title_opts=opts.TitleOpts(title='区域分布'),
                     xaxis_opts=opts.AxisOpts(
        axislabel_opts={"rotate": 45}, ),
    yaxis_opts=opts.AxisOpts(max_=700))

)
line1 = (Line(init_opts=opts.InitOpts(theme=ThemeType.MACARONS))
         .add_xaxis(x)
         .add_yaxis('租金均价（元/平米）', group_data['均价'].values.tolist(),
                    yaxis_index=1,
                    # linestyle_opts=opts.LineStyleOpts(color="#7048e8"),
                    # color='#7048e8',

                    ))

bar1.overlap(line1)

group_data = df.groupby(['行政区', '小区'])
group_data = group_data.agg({'租金': ['sum'], '面积': ['sum']})
group_data['均价'] = round(group_data['租金'] / group_data['面积'], 2)
group_data = group_data.reset_index()
data = group_data.sort_values('均价', ascending=True).tail(10)
bar2 = (
    Bar(init_opts=opts.InitOpts(theme=ThemeType.MACARONS))
    .add_xaxis(data['区域'].values.tolist())
    .add_yaxis('单位平方价格(元/平米)', data['均价'].values.tolist())
    .reversal_axis()
    .set_series_opts(label_opts=opts.LabelOpts(position="right"))
    .set_global_opts(title_opts=opts.TitleOpts(title='最贵小区Top10'),
                     xaxis_opts=opts.AxisOpts(name_rotate=60, axislabel_opts={"rotate": 45}))
)

df['房间数'] = df['户型'].str.split('室').str[0].astype(int)
amount_rooms = df.groupby(by='房间数')['房间数'].count()
bar3 = (
    Bar(init_opts=opts.InitOpts(theme=ThemeType.MACARONS))
    .add_xaxis(amount_rooms.index.tolist())
    .add_yaxis('户型/居室', amount_rooms.values.tolist())
    .set_global_opts(title_opts=opts.TitleOpts(title='房子户型'),
                     xaxis_opts=opts.AxisOpts(name_rotate=60, axislabel_opts={"rotate": 45}))
)


tab = Tab()
tab.add(pie1, "按行政区分布")
tab.add(bar1, "按地铁站点分布")
tab.add(bar2, "单位面积最贵小区 Top10")
tab.add(bar3,  "按户型分布")
tab.render()