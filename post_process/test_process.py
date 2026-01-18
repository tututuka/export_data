# -*- coding: utf-8 -*-


from common import error
from data_mgr import DataManager

buff_data = None

def prepare_data():
	global buff_data
	buff_data = DataManager().get_sheet_data_by_data_name("buff_data")
	return True


def post_process():
	if not prepare_data():
		error.gen_error(err="xxxxx")
		return False

	global buff_data
	post_data = {}

	for id, raw_data in buff_data.items():
		state_limit = raw_data["state_limit"]
		post_data[id] = state_limit

	return {
		"post_buff_data": post_data
	}

