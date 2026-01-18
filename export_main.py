# -*- coding: utf-8 -*-

import os
import json

from common import error
from common import consts

import data_mgr
import rule_mgr
import post_process_mgr


def load_cfg():
	with open("./cfg.json", "r") as f:
		cfg = json.load(f)

	excel_path = cfg.get("excel_path", None)
	if excel_path and os.path.exists(excel_path):
		consts.EXCEL_PATH = excel_path
		print("[load_cfg] fix consts.EXCEL_PATH to ", excel_path)

	save_path = cfg.get("save_path", None)
	if save_path:
		consts.OUTPUT_PATH = save_path
		print("[load_cfg] fix consts.OUTPUT_PATH to ", save_path)

	output_types = cfg.get("output_types", None)
	if output_types:
		for output_type in output_types:
			if output_type not in consts.SaveDataTypes.VALID_SAVE_DATA_TYPE_LIST:
				error.gen_error("[load_cfg] invalid output_types: {}".format(output_types))
				return

		consts.OUTPUT_TYPE_LIST = output_types
		print("[load_cfg] fix consts.OUTPUT_TYPE_LIST to ", output_types)


def main():
	print("\n=========================== start load config ===========================")
	load_cfg()

	# 读excel
	print("\n=========================== start read excels ===========================")
	data_mgr.DataManager().read_all_excel(consts.EXCEL_PATH)
	if error.get_err_cnt():
		error.show_all_errors()
		return

	# 后处理
	print("\n=========================== start post_process ===========================")
	post_process_mgr.PostProcessMgr().prepare_post_process()
	post_process_mgr.PostProcessMgr().post_process()
	if error.get_err_cnt():
		error.show_all_errors()
		return

	# 导表检查
	print("\n=========================== start check rules ===========================")
	rule_mgr.RuleMgr().prepare_check_rules()
	rule_mgr.RuleMgr().check_rules()
	if error.get_err_cnt():
		error.show_all_errors()
		return

	# 保存数据
	print("\n=========================== start save data ===========================")
	data_mgr.DataManager().save_data()
	if error.get_err_cnt():
		error.show_all_errors()
		return

if __name__ == "__main__":
	main()