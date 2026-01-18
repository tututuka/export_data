# -*- coding: utf-8 -*-

import xlrd

# region --------------- singleton ---------------
class Singleton(object):
	def init(self):
		pass

	def __new__(cls, *args, **kwargs):
		if not hasattr(cls, "_instance"):
			cls._instance = object.__new__(cls)
			cls._instance.init(*args, **kwargs)
		return cls._instance


class TestSingleton(Singleton):
	def init(self, *args, **kwargs):
		self.args = args
		self.kwargs = kwargs

# endregion --------------- singleton ---------------


def get_excel_sheets(file_path):
	excel = xlrd.open_workbook(file_path)

	new_wb = {}
	for sheet_name in excel.sheet_names():
		sheet = excel.sheet_by_name(sheet_name)
		new_wb[sheet_name] = sheet
	return new_wb


def read_cell(sheet, row, col):
	value = sheet.cell_value(rowx=row, colx=col)
	return value


if __name__ == "__main__":
	print(TestSingleton(1).args)
	print(TestSingleton(2).args)
