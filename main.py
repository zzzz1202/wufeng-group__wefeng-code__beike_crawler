# encoding: utf8
import re
from datetime import datetime
import requests
from bs4 import BeautifulSoup
import pandas as pd


class Beike(object):

    def __init__(self):

        self.columns = ['区域', '标题', '户型', '面积', '朝向', '维护时间', '入住时间', '楼层', '电梯', '用水', '用电', '燃气',
                        '租期', '看房', '配套', '付款方式', '租金', '押金', '服务费', '中介费', '位置', '链接', '其他标签']

        self.file_name = f"./house_data/{datetime.now().strftime('%Y%m%d %H:%M:%S')}贝壳租客数据汇总.xlsx"

        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/70.0.3538.102 Safari/537.36'
        }
        self.host = 'https://sz.zu.ke.com'

        self.url = 'https://sz.zu.ke.com/ditiezufang/li110460692/#contentList'

    def get_info(self, base_info, tag):
        """
        抓取基本信息
        :param base_info:
        :param tag:
        :return:
        """
        result = re.search('<li class="fl oneline">{}：(.*?)</li>'.format(tag), base_info.decode())
        return result.group(1) if result else ""

    def get_detail(self, url):
        """
        获取房源详情
        :param url:
        :return:
        """
        resp = requests.get(url, headers=self.headers)
        resp_soup = BeautifulSoup(resp.text, 'html.parser')
        base_info = resp_soup.find('div', {'class': 'content__article__info'})
        size = self.get_info(base_info, '面积')
        forward = self.get_info(base_info, '朝向')
        update_time = self.get_info(base_info, '维护')
        check_in = self.get_info(base_info, '入住')
        floor = self.get_info(base_info, '楼层')
        lift = self.get_info(base_info, '电梯')
        water = self.get_info(base_info, '用水')
        elec = self.get_info(base_info, '用电')
        gas = self.get_info(base_info, '燃气')
        rent_term = self.get_info(base_info, '租期')
        look = self.get_info(base_info, '看房')
        supporting = "/".join([item.text.replace('配套设施', '').strip() for item in
                               resp_soup.find('ul', {'class': 'content__article__info2'}).find_all('li', {
                                   'class': 'fl oneline'})]).strip("/")  # 配套设施，遍历组成一个字符串
        cost_content = resp_soup.find_all('li', {'class': 'table_col'})
        pay_method = cost_content[5].text  # 付款方式
        rent = cost_content[6].text  # 租金
        deposit = cost_content[7].text  # 押金
        service_fee = cost_content[8].text  # 服务费
        agency_fee = cost_content[9].text  # 中介费

        location = "/".join(
            [item.text.replace(" ", "").replace("\n", "") for item in
             resp_soup.find('div', {'class': 'content__article__info4'}).find_all('ul')]).strip("/")
        return [size, forward, update_time, check_in, floor, lift, water, elec, gas, rent_term, look,
                supporting, pay_method, rent, deposit, service_fee,
                agency_fee, location]

    def get_house_info(self, resp_soup):

        """
        获取房屋基本信息
        :param resp_soup:
        :return:
        """

        result = list()

        # 过滤出该页的租房信息
        # data-ad_type 0 过滤掉公寓类的广告
        item_list = resp_soup.find_all('div',
                                       attrs={'class': 'content__list--item', 'data-el': 'listItem',
                                              'data-ad_type': 0})

        # 遍历，获取每一间房的具体信息
        for num, item in enumerate(item_list, start=1):

            # 提取房屋信息：所在区域、名称、描述、户型、标签
            title = item.find('p', {'class': 'content__list--item--title'}).text.strip()
            des = item.find('p', {'class': 'content__list--item--des'}).text.split('/')
            location = des[-5].strip()  # 位置
            house_type = des[-2].strip()  # 户型
            tags = item.find('p', {'class': 'content__list--item--bottom oneline'}).text.replace('\n', '/').strip('/')

            # 获取房屋其他具体信息(面积、朝向、楼层等)
            url = self.host + item.find('a', {'class': 'twoline'}).get('href')
            detail = self.get_detail(url)

            result.append([location, title, house_type, *detail, url, tags])
            print("已抓取{}条".format(num))

        return result

    def get_page(self, url):
        """
        获取总页数 & 首页
        :return:
        """
        resp = requests.get(url, headers=self.headers)

        first_page_resp_soup = BeautifulSoup(resp.text, 'html.parser')

        # 提取总页数
        page_div = first_page_resp_soup.find('div', attrs={'class': 'content__pg'})
        page_count = int(page_div.get('data-totalpage'))
        print("共 {} 页".format(page_count))

        return first_page_resp_soup, page_count

    def run(self):
        """
        租房信息抓取入口函数
        :return:
        """

        # 获取第一页 & 总页数
        first_page_resp_soup, page_count = self.get_page(self.url)

        page = input("请输入需要抓取的总页数: ")

        if not page.isdigit():
            print("输入的页数有误")
            return

        if not int(page):
            return

        if int(page) < page_count:
            page_count = int(page)

        house_info = list()

        print("开始抓取第 1 页")
        result = self.get_house_info(first_page_resp_soup)
        house_info.extend(result)

        # 遍历获取剩余页码的房屋信息
        for i in range(1, page_count):
            print("开始抓取第 {} 页".format(i + 1))
            resp = requests.get('https://sz.zu.ke.com/ditiezufang/li110460692' + 'pg{}/#contentList'.format(i + 1),
                                headers=self.headers)
            resp_soup = BeautifulSoup(resp.text, 'html.parser')

            result = self.get_house_info(resp_soup)

            house_info.extend(result)

        # 将数据写入excel
        data = pd.DataFrame(result, columns=self.columns)
        data.to_excel(self.file_name)
        print("数据成功写入excel")


if __name__ == '__main__':

    beike = Beike()

    try:
        beike.run()
    except KeyboardInterrupt:
        print("程序被手动终止")
