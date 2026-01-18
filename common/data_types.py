# -*- coding: utf-8 -*-
# --------------------------------
#
# 本模块主要将定义各类型数据的情况
#
# --------------------------------

import abc
import re
from datetime import datetime
import time


class typeBase(object):
	__metaclass__ = abc.ABCMeta

	def __init__(self, re_expression):
		self.re_exp = re_expression

	def valid(self, input_data):
		re_title = re.findall(self.re_exp, input_data)
		if re_title != []:
			return True
		return False

	@abc.abstractmethod
	def readData(self, cell_value):
		# 处理数据读取，并校验数据
		pass

	@abc.abstractmethod
	def getEmpty(self):
		# 处理excel里没填数据的情况，用于导表写文件
		pass

	@abc.abstractmethod
	def isEmpty(self, value):
		# 处理excel里没填数据的情况，用于导表写文件和检查判断
		pass


class dataInt(typeBase):
	def __init__(self, re_exp):
		super(dataInt, self).__init__(re_exp)

	def readData(self, cell_value):
		try:
			cell_value = float(cell_value)
		except:
			return None
		int_part = int(cell_value)
		if int_part == cell_value:
			return int_part
		else:
			return None

	def getEmpty(self):
		return 0

	def isEmpty(self, value):
		return value == 0


class dataFloat(typeBase):
	def __init__(self, re_exp):
		super(dataFloat, self).__init__(re_exp)

	def readData(self, cell_value):
		try:
			cell_value = float(cell_value)
		except:
			return None
		return cell_value

	def getEmpty(self):
		return 0.0

	def isEmpty(self, value):
		return value == 0.0


class dataList(typeBase):
	def __init__(self, re_exp):
		super(dataList, self).__init__(re_exp)

	def readData(self, cell_value):
		if cell_value in [None, ""]:
			return ()
		if isinstance(cell_value, (int, float)):
			return tuple([cell_value])

		try:
			cell_value = eval(cell_value)
		except:
			return None
		if isinstance(cell_value, (str, int, float)):
			return tuple([cell_value])
		try:
			cell_value = tuple(cell_value)
		except:
			return None
		return cell_value

	def getEmpty(self):
		return ()

	def isEmpty(self, value):
		return value == ()


class dataStr(typeBase):
	def __init__(self, re_exp):
		super(dataStr, self).__init__(re_exp)

	def readData(self, cell_value):
		try:
			cell_value = str(cell_value)
		except:
			return None
		return cell_value.strip()

	def getEmpty(self):
		return ""

	def isEmpty(self, value):
		return value == ""


class dataBool(typeBase):
	def __init__(self, re_exp):
		super(dataBool, self).__init__(re_exp)

	def readData(self, cell_value):
		if isinstance(cell_value, str):
			if cell_value.strip().lower() == 'true':
				return True
			elif cell_value.strip().lower() == 'false':
				return False
		try:
			cell_value = bool(int(cell_value))
		except:
			return None
		return cell_value

	def getEmpty(self):
		return False

	def isEmpty(self, value):
		return value == False


class dataTime(typeBase):
	def __init__(self, re_exp):
		super(dataTime, self).__init__(re_exp)

	def readData(self, cell_value):
		# 输入为时间格式的字符串，格式只能符合以下三种之一'%Y-%m-%d %H:%M:%S'，'%Y-%m-%d %H:%M'，'%Y-%m-%d'
		# 如果不符合格式，则返回None
		if isinstance(cell_value, datetime):
			date = cell_value
		else:
			try:
				date = datetime.strptime(str(cell_value), '%Y-%m-%d %H:%M:%S')
			except:
				try:
					date = datetime.strptime(str(cell_value), '%Y-%m-%d %H:%M')
				except:
					try:
						date = datetime.strptime(str(cell_value), '%Y-%m-%d')
					except:
						return None

		return int(time.mktime(date.timetuple()))

	def getEmpty(self):
		return 0

	def isEmpty(self, value):
		return value == 0


class dataDict(typeBase):
	def __init__(self, re_exp):
		super(dataDict, self).__init__(re_exp)

	def readData(self, cell_value):
		if cell_value in [None, ""]:
			return {}
		cell_value = cell_value.encode('utf-8')
		try:
			cell_value = eval(cell_value)
		except:
			return None
		if type(cell_value) != dict:
			return None
		return cell_value

	def getEmpty(self):
		return {}

	def isEmpty(self, value):
		return value == {}


DATA_TYPE_MAP = {
	r'^int$': dataInt(r'^int$'),
	r'^float$': dataFloat(r'^float$'),
	r'^list$': dataList(r'^list$'),
	r'^str$': dataStr(r'^str$'),
	r'^bool$': dataBool(r'^bool$'),
	r'^time$': dataTime(r'^time$'),
	r'^time_stamp$': dataTime(r'^time_stamp$'),
	r'^dict$': dataDict(r'^dict$'),
}


def get_type_class(type_str):
	global DATA_TYPE_MAP
	for each_re, type_class in DATA_TYPE_MAP.items():
		match = re.findall(each_re, type_str)
		if match != []:
			return type_class
	return None



