# -*- coding: utf-8 -*-

import re
import xlrd

from common import utils
from common import consts
from common import data_types
from common.error import gen_error


RE_FIELD_NAME_LIST = re.compile(u'[\[0-9]+]')
RE_FIELD_NAME_DICT_KEY = re.compile(u'{key_[0-9]+}')
RE_FIELD_NAME_DICT_VALUE = re.compile(u'{value_[0-9]+}')


def load_sheet(excel, sheet_name):
	sheet_dict = utils.get_excel_sheets(excel)
	return sheet_dict[sheet_name]


class FieldDefine(object):
	# 某个字段的定义
	def __init__(self, col_idx, name_value, label_value, type_value, default_value):
		self.col_idx = col_idx
		self.name_value = name_value
		self.label_value = label_value
		self.type_value = type_value  # optional required unique
		self.default_value = default_value


class SheetDefine(object):
	def __init__(self, excel, sheet_name):
		self.excel = excel					# excel 路径
		self.sheet_name = sheet_name		# sheet 名字

		self.data_name = None				# 导出的名字
		self.output_type = None				# 导出类型
		self.primary_key_col_idx = None		# pk 是哪一列

		self.all_field_defines = {}			# col_idx to FieldDefine
		self.list_infos = {}
		self.dict_infos = {}

		self.raw_datas = {}
		self.export_data_res = {}

	def add_field_define(self, col_idx, field_define):
		self.all_field_defines[col_idx] = field_define
		if field_define.name_value == consts.PRIMARY_KEY:
			self.primary_key_col_idx = col_idx

	# region --------------- list or dict ---------------
	def init_merge_fields(self):
		dict_err, dict_infos = self.get_dict_fields()
		if dict_err:
			return dict_err

		list_err, list_infos = self.get_list_fields()
		if list_err:
			return list_err

		dict_fileds = dict_infos.keys()
		list_fileds = list_infos.keys()
		repeat_field_names = set(dict_fileds) & set(list_fileds)
		if repeat_field_names:
			err = "repeat merge key : {}".format(repeat_field_names)
			return gen_error(err, excel=self.excel, sheet=self.sheet_name)

		self.dict_infos = dict_infos
		self.list_infos = list_infos
		return None

	def get_dict_fields(self):
		all_merge_dict_fields = {}
		for col_idx, field_define in self.all_field_defines.items():
			filed_name = field_define.name_value
			dict_key_search_res = RE_FIELD_NAME_DICT_KEY.search(filed_name)
			dict_value_search_res = RE_FIELD_NAME_DICT_VALUE.search(filed_name)

			if dict_key_search_res:
				group = dict_key_search_res.group()
				real_field_name = filed_name.replace(group, "")
				idx = int(group[5:-1])
				if real_field_name not in all_merge_dict_fields:
					all_merge_dict_fields[real_field_name] = {}
				if idx not in all_merge_dict_fields[real_field_name]:
					all_merge_dict_fields[real_field_name][idx] = {}

				if "key" in all_merge_dict_fields[real_field_name][idx]:
					err = "dict field {} - repeat `key`".format(real_field_name)
					return gen_error(err, excel=self.excel, sheet=self.sheet_name), None
				all_merge_dict_fields[real_field_name][idx]["key"] = col_idx

			elif dict_value_search_res:
				group = dict_value_search_res.group()
				real_field_name = filed_name.replace(group, "")
				idx = int(group[7:-1])

				if real_field_name not in all_merge_dict_fields:
					all_merge_dict_fields[real_field_name] = {}
				if idx not in all_merge_dict_fields[real_field_name]:
					all_merge_dict_fields[real_field_name][idx] = {}

				if "value" in all_merge_dict_fields[real_field_name][idx]:
					err = "dict field {} - repeat value".format(real_field_name)
					return gen_error(err, excel=self.excel, sheet=self.sheet_name), None

				all_merge_dict_fields[real_field_name][idx]["value"] = col_idx

		# 检查value是否按照顺序配置
		for merged_field, merged_field_cfg in all_merge_dict_fields.items():
			idx_list = merged_field_cfg.keys()
			max_idx = max(idx_list)
			min_idx = min(idx_list)
			flag1 = len(idx_list) == 1 and 0 not in idx_list
			if min_idx < 0 or flag1 or len(idx_list) != max_idx - min_idx + 1:
				err = "dict field `{}` - idx not continuous : {}".format(merged_field, idx_list)
				return gen_error(err, excel=self.excel, sheet=self.sheet_name), None

			for idx, value in merged_field_cfg.items():
				if 'key' not in value or 'value' not in value:
					err = "dict_field(`{}`) idx(`{}`) : key or value absent".format(merged_field, idx)
					return gen_error(err, excel=self.excel, sheet=self.sheet_name), None
		return None, all_merge_dict_fields

	def get_list_fields(self):
		all_merge_list_fields = {}
		for col_idx, field_define in self.all_field_defines.items():
			filed_name = field_define.name_value
			list_search_res = RE_FIELD_NAME_LIST.search(filed_name)
			if not list_search_res:
				continue

			group = list_search_res.group()
			real_field_name = filed_name.replace(group, "")
			idx = int(group[1:-1])
			if real_field_name not in all_merge_list_fields:
				all_merge_list_fields[real_field_name] = {}
			if idx in all_merge_list_fields[real_field_name]:
				return gen_error("list field {} - repeat idx {}".format(real_field_name, idx)), None
			all_merge_list_fields[real_field_name][idx] = col_idx

		# 检查list是否按照顺序配置
		for merged_field, merged_field_cfg in all_merge_list_fields.items():
			idx_list = merged_field_cfg.keys()
			max_idx = max(idx_list)
			min_idx = min(idx_list)
			if min_idx < 0 or len(idx_list) != max_idx - min_idx + 1:
				err = "list field {} - idx not continuous : {}".format(merged_field, idx_list)
				return gen_error(err, excel=self.excel, sheet=self.sheet_name), None
		return None, all_merge_list_fields
	# endregion --------------- list or dict ---------------

	def check_sheet(self, sheet=None):
		# 检查表格式
		excel, sheet_name = self.excel, self.sheet_name
		if sheet is None:
			sheet = load_sheet(excel, sheet_name)

		# check is valid sheet
		if sheet.nrows < consts.SHEET_MIN_ROW:
			err_str = "sheet rows is less then {}".format(consts.SHEET_MIN_ROW)
			return gen_error(err=err_str, excel=excel, sheet=sheet_name)

		if sheet.ncols < consts.SHEET_MIN_COL:
			err_str = "sheet cols is less then {}".format(consts.SHEET_MIN_COL)
			return gen_error(err=err_str, excel=excel, sheet=sheet_name)

		# 检查表名是否合法
		data_name = utils.read_cell(sheet, *consts.DATA_NAME_POS)
		data_name_split = str(data_name).split('/')
		data_name = data_name_split[0].strip()
		if not data_name or data_name[-5:] != "_data":
			err_str = "table_name not end with '_data'"
			return gen_error(err=err_str, excel=excel, sheet=sheet_name, row=consts.DATA_NAME_POS[0], col=consts.DATA_NAME_POS[1])

		# 获取输出类型
		output_type = consts.OutputType.COMMON
		if len(data_name_split) > 1:
			out_type_str = data_name_split[1].strip()
			if out_type_str not in consts.OutputType.VALID_OUTPUT_TYPE_LIST:
				err_str = "invalid output type"
				return gen_error(err=err_str, excel=excel, sheet=sheet_name, row=consts.DATA_NAME_POS[0], col=consts.DATA_NAME_POS[1])
			output_type = out_type_str

		if utils.read_cell(sheet, *consts.NAME_POS) != 'Name':
			err_str = "Name is absent"
			return gen_error(err=err_str, excel=excel, sheet=sheet_name, row=consts.NAME_POS[0], col=consts.NAME_POS[1])

		if utils.read_cell(sheet, *consts.TYPE_POS) != 'Type':
			err_str = "Type is absent"
			return gen_error(err=err_str, excel=excel, sheet=sheet_name, row=consts.TYPE_POS[0], col=consts.TYPE_POS[1])

		if utils.read_cell(sheet, *consts.LABEL_POS) != 'Label':
			err_str = "Label is absent"
			return gen_error(err=err_str, excel=excel, sheet=sheet_name, row=consts.LABEL_POS[0], col=consts.LABEL_POS[1])

		if utils.read_cell(sheet, *consts.DEFAULT_VALUE_POS) != 'Default':
			err_str = "Default is absent"
			return gen_error(err=err_str, excel=excel, sheet=sheet_name, row=consts.DEFAULT_VALUE_POS[0], col=consts.DEFAULT_VALUE_POS[1])

		# 检查每一个属性是否合法
		all_keys = {}
		for col_idx in range(2, sheet.ncols):
			name_value = utils.read_cell(sheet, consts.NAME_POS[0], col_idx).strip()
			label_value = utils.read_cell(sheet, consts.LABEL_POS[0], col_idx).strip()
			type_value = utils.read_cell(sheet, consts.TYPE_POS[0], col_idx).strip()
			default_value = utils.read_cell(sheet, consts.DEFAULT_VALUE_POS[0], col_idx)

			if name_value in all_keys:
				err_str = "repeat key in {} and {}".format(all_keys[name_value], (consts.NAME_POS[0], col_idx))
				return gen_error(err=err_str, excel=excel, sheet=sheet_name, row=consts.NAME_POS[0], col=col_idx)

			if label_value not in consts.LabelType.VALID_LABEL_TYPES:
				err_str = "repeat key in {} and {}".format(all_keys[name_value], (consts.NAME_POS[0], col_idx))
				return gen_error(err=err_str, excel=excel, sheet=sheet_name, row=consts.LABEL_POS[0], col=col_idx)

			type_class = data_types.get_type_class(type_value)
			if not type_class:
				err_str = "invalid type {}".format(type_value)
				return gen_error(err=err_str, excel=excel, sheet=sheet_name, row=consts.TYPE_POS[0], col=col_idx)

			if default_value and type_class.readData(default_value) is None:
				err_str = "invalid default value {}".format(default_value)
				return gen_error(err=err_str, excel=excel, sheet=sheet_name, row=consts.DEFAULT_VALUE_POS[0], col=col_idx)

			real_default_value = type_class.readData(default_value)

			all_keys[name_value] = (consts.NAME_POS[0], col_idx)

			field_define = FieldDefine(col_idx, name_value, label_value, type_value, real_default_value)
			self.add_field_define(col_idx, field_define)

		if consts.PRIMARY_KEY not in all_keys:
			err_str = "no primary key `id`"
			return gen_error(err=err_str, excel=excel, sheet=sheet_name)

		self.data_name = data_name
		self.output_type = output_type

		return self.init_merge_fields()

	def load_sheet_data(self, sheet):
		ret = True
		if sheet is None:
			sheet = load_sheet(self.excel, self.sheet_name)

		# 首先确定有没有主键
		valid_row_idx = []
		for row_idx in range(consts.SHEET_MIN_ROW, sheet.nrows):
			cell_value = utils.read_cell(sheet, row_idx, self.primary_key_col_idx)
			if not cell_value:
				continue
			valid_row_idx.append(row_idx)

		# 读取这些行的数据
		raw_datas = {}
		unique_filed_data_for_check = {}
		for col_idx in range(consts.SHEET_MIN_COL, sheet.ncols):
			type_value = self.all_field_defines[col_idx].type_value
			default_value = self.all_field_defines[col_idx].default_value
			label_value = self.all_field_defines[col_idx].label_value
			type_class = data_types.get_type_class(type_value)
			type_empty_value = type_class.getEmpty()

			for row_idx in valid_row_idx:
				if row_idx not in raw_datas:
					raw_datas[row_idx] = {}

				# 读取字段
				cell_data = None
				cell_value = utils.read_cell(sheet, row_idx, col_idx)
				if cell_value:
					cell_data = type_class.readData(cell_value)
					if cell_data is None:  # 填写的内容和字段类型不匹配
						err = "invalid data(`{}`) in pos({}) required_type(`{}`) ".format(cell_value, (row_idx, col_idx), type_value)
						gen_error(err=err, excel=self.excel, sheet=self.sheet_name, row=row_idx, col=col_idx)
						ret = False
						continue

				# 如果字段为空
				if cell_data is None:
					if label_value in consts.LabelType.NO_EMPTY_TYPES:
						err_str = "pos({}) is required".format((row_idx, col_idx))
						gen_error(err=err_str, excel=self.excel, sheet=self.sheet_name, row=row_idx, col=col_idx)
						ret = False
						continue
					else:
						cell_data = default_value if default_value is not None else type_empty_value

				# 必须要唯一的字段
				if label_value in consts.LabelType.UNIQUE_TYPES:
					if col_idx not in unique_filed_data_for_check:
						unique_filed_data_for_check[col_idx] = {}
					if label_value == consts.LabelType.UNIQUE or (label_value == consts.LabelType.UNIQUE_OR_EMPTY and cell_value):
						if cell_data in unique_filed_data_for_check[col_idx]:
							err_str = "repeat_data(`{}`) in unique_col(`{}`) for row({} & {})".format(
								cell_data, xlrd.colname(col_idx), row_idx+1, unique_filed_data_for_check[col_idx][cell_data]+1)
							gen_error(err=err_str, excel=self.excel, sheet=self.sheet_name, row=row_idx, col=col_idx)
							ret = False
							continue
						unique_filed_data_for_check[col_idx][cell_data] = row_idx

				raw_datas[row_idx][col_idx] = cell_data
		self.raw_datas = raw_datas
		return ret

	def raw_data_to_dict(self):
		export_data_res = {}
		for _, row_datas in self.raw_datas.items():
			single_row_data = {}  # 单行数据
			for col_idx, data in row_datas.items():
				name_value = self.all_field_defines[col_idx].name_value
				single_row_data[name_value] = data

			pk = single_row_data[self.all_field_defines[self.primary_key_col_idx].name_value]
			if pk and pk not in export_data_res:
				export_data_res[pk] = single_row_data

		# 处理 list
		for field_name, list_info in self.list_infos.items():
			for pk in export_data_res.keys():
				tmp_list = []
				row_col_idx_to_data = export_data_res[pk]
				for list_idx in range(len(list_info)):
					col_idx = list_info[list_idx]
					name_value = self.all_field_defines[col_idx].name_value
					value = row_col_idx_to_data.pop(name_value, None)
					tmp_list.append(value)
				row_col_idx_to_data[field_name] = tmp_list

		# 处理 value
		for field_name, dict_info in self.dict_infos.items():
			for pk in export_data_res.keys():
				tmp_dict = {}
				row_col_idx_to_data = export_data_res[pk]
				for list_idx in range(len(dict_info)):

					key_col_idx = dict_info[list_idx]['key']
					key_name = self.all_field_defines[key_col_idx].name_value

					value_col_idx = dict_info[list_idx]['value']
					value_name = self.all_field_defines[value_col_idx].name_value

					key = row_col_idx_to_data.pop(key_name, None)
					value = row_col_idx_to_data.pop(value_name, None)
					tmp_dict[key] = value
				row_col_idx_to_data[field_name] = tmp_dict
		self.export_data_res = export_data_res

	# region ---------------- 外部调用 ----------------
	def get_sheet_output_type(self):
		return self.output_type

	def get_data(self):
		return self.export_data_res
	# endregion ---------------- 外部调用 ----------------