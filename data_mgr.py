# -*- coding: utf-8 -*-

import os

from common import error
from common import utils
from common import consts
from common import data_save
from common import sheet as sheet_wrapper


class DataManager(utils.Singleton):
	def init(self):
		self.all_sheets = {}  					# {excel_path: {sheet_name: SheetDefine}}
		self.data_name_to_sheet_source = {}		# {data_name: sheets}
		self.post_process_data = {}				# {data_name: post_process_data}

	def get_sheet_data_by_data_name(self, data_name):
		sheet_define = self.get_sheet_define_by_data_name(data_name)
		if sheet_define is None:
			return None
		return sheet_define.get_data()

	def get_sheet_define_by_data_name(self, data_name):
		sheet_source_info = self.data_name_to_sheet_source.get(data_name, None)
		if sheet_source_info is None:
			return None
		return self.all_sheets.get(sheet_source_info[0], {}).get(sheet_source_info[1], None)

	# region ------------------- 读取excel -------------------
	def read_all_excels_impl(self, base_path):
		all_excels = {}
		for root, _, files in os.walk(base_path):
			for file in files:
				if file.startswith("~"):
					continue

				abs_path = os.path.join(root, file)
				sheet_dict = utils.get_excel_sheets(abs_path)

				# check_sheets
				valid_sheet_dict = {}
				for sheet_name, sheet in sheet_dict.items():
					is_succ, sheet_define = self.load_single_sheet(sheet, excel=abs_path, sheet_name=sheet_name)
					if not is_succ:
						print("[load_sheet][fail] ", os.path.split(abs_path)[-1], sheet_name)
						continue
					print("[load_sheet][success] excel -", os.path.split(abs_path)[-1], ", sheet -", sheet_name)

					valid_sheet_dict[sheet_name] = sheet_define
				all_excels[abs_path] = valid_sheet_dict
		return all_excels

	def load_single_sheet(self, sheet, excel=u"", sheet_name=u""):
		sheet_define = sheet_wrapper.SheetDefine(excel, sheet_name)
		# 读取表格数据
		err = sheet_define.check_sheet(sheet)
		if err:
			return False, None

		if not sheet_define.load_sheet_data(sheet):
			return False, None

		sheet_define.raw_data_to_dict()
		return True, sheet_define

	def read_all_excel(self, excel_path):
		sheet_dict = self.read_all_excels_impl(excel_path)
		self.all_sheets = sheet_dict

		data_name_to_sheet_source = {}
		for excel_path, sheet_infos in self.all_sheets.items():
			for sheet_name, sheet_define in sheet_infos.items():
				# sheet 的表名重复
				encode_excel_info = (excel_path, sheet_name)
				if sheet_define.data_name in data_name_to_sheet_source:
					tmp_source = data_name_to_sheet_source[sheet_define.data_name]
					encode_excel_info1 = "({} {})".format(str(tmp_source[0].encode("utf-8")), str(tmp_source[1].encode("utf-8")))
					encode_excel_info2 = "({} {})".format(str(encode_excel_info[0].encode("utf-8")), str(encode_excel_info[1].encode("utf-8")))
					error.gen_error("repeat data_name : {} in {} and {}".format(
						sheet_define.data_name, encode_excel_info1, encode_excel_info2))

				data_name_to_sheet_source[sheet_define.data_name] = encode_excel_info
		self.data_name_to_sheet_source = data_name_to_sheet_source
	# endregion ------------------- 读取excel -------------------

	# region ------------------- 后处理得到的data -------------------
	def add_post_process_data(self, data_name, output_type, data):
		if output_type not in consts.OutputType.VALID_OUTPUT_TYPE_LIST:
			error.gen_error("add_post_process_data - invalid output_type(`{}`) for `{}`".format(output_type, data_name))
			return

		if data_name in self.post_process_data or data_name in self.data_name_to_sheet_source:
			error.gen_error("add_post_process_data - repeat data(`{}`)".format(data_name))
			return

		self.post_process_data[data_name] = {
			"output_type": output_type,
			"data": data,
		}

	# endregion ------------------- 后处理得到的data -------------------

	def save_data(self):
		to_save_infos = {}
		for data_name in self.data_name_to_sheet_source.keys():
			sheet_define = self.get_sheet_define_by_data_name(data_name)
			if sheet_define is None:
				continue
			to_save_infos[data_name] = {
				"output_type": sheet_define.get_sheet_output_type(),
				"data": sheet_define.get_data(),
			}

		for data_name, data_info in self.post_process_data.items():
			to_save_infos[data_name] = data_info

		for save_file_format in consts.OUTPUT_TYPE_LIST:
			for data_name, data_info in to_save_infos.items():
				print("[save_data] ", data_name)
				data = data_info["data"]
				output_type = data_info["output_type"]
				if output_type == consts.OutputType.IGNORE:
					print("[save_data][ignore] ", data_name)
					continue

				base_path = "{}/{}/{}".format(consts.OUTPUT_PATH, save_file_format, output_type)
				if not os.path.exists(base_path):
					os.makedirs(base_path)
				data_save.save_data(base_path, data_name, data, res_type=save_file_format)

