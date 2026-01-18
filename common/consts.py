# -*- coding: utf-8 -*-

EXCEL_PATH = "./excels"
OUTPUT_PATH = "./output"
OUTPUT_TYPE_LIST = ["json"]

RULE_PATH = "./rules"
POST_PROCESS_PATH = "./post_process"

class SaveDataTypes(object):
	JSON = "json"
	PYTHON = "py"

	VALID_SAVE_DATA_TYPE_LIST = [JSON, PYTHON]

class LabelType(object):
	REQUIRED = "required"
	OPTIONAL = "optional"
	UNIQUE = "unique"
	UNIQUE_OR_EMPTY = "unique_or_empty"

	NO_EMPTY_TYPES = (REQUIRED, UNIQUE)
	UNIQUE_TYPES = (UNIQUE, UNIQUE_OR_EMPTY)
	VALID_LABEL_TYPES = (REQUIRED, OPTIONAL, UNIQUE, UNIQUE_OR_EMPTY)


class OutputType(object):
	COMMON = "common"
	CLIENT = "cli"
	SERVER = "svr"
	IGNORE = "ignore"

	VALID_OUTPUT_TYPE_LIST = (COMMON, CLIENT, SERVER, IGNORE)


SHEET_MIN_ROW = 6
SHEET_MIN_COL = 2

DATA_NAME_POS = (0, 0)
NAME_POS = (2, 1)
TYPE_POS = (3, 1)
LABEL_POS = (4, 1)
DEFAULT_VALUE_POS = (5, 1)

PRIMARY_KEY = "id"
