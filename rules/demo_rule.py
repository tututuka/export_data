# -*- coding: utf-8 -*-

from common import error
from data_mgr import DataManager

buff_data_define = None

def prepare_data():
	global buff_data_define
	buff_data_define = DataManager().get_sheet_define_by_data_name("buff_data")
	return True


def check_rule():
	if not prepare_data():
		error.gen_error(err="buff_data is absent")
		return False

	global buff_data_define
	buff_data = buff_data_define.get_data()
	excel = buff_data_define.excel
	sheet = buff_data_define.sheet_name
	# for id, raw_data in buff_data.items():
	# 	buff_icon = raw_data["buff_icon"]
	# 	if buff_icon > 6000:
	# 		error.gen_error(err="buff_icon should less than 6000", excel=excel, sheet=sheet, pk=id)

	return True

