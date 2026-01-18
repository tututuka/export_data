# -*- coding: utf-8 -*-

import os
import json

from common.consts import SaveDataTypes

def save_data(save_path, data_name, data, res_type=SaveDataTypes.JSON):
	if res_type == SaveDataTypes.PYTHON:
		postfix = SaveDataTypes.PYTHON
		to_write_data = save_py(data)
	else:
		postfix = SaveDataTypes.JSON
		to_write_data = json.dumps(data, indent=4)

	real_save_path = os.path.join(save_path, "{}.{}".format(data_name, postfix))
	with open(real_save_path, "w") as f:
		f.write(to_write_data)
	return True

def save_py(data):
	to_write_data = "# -*- coding: utf-8 -*-\n\n"
	to_write_data += "data = {\n"
	for k, v in data.items():
		to_write_str = "\t{}: {},\n".format(k, v)
		to_write_data += to_write_str
	to_write_data += "}"

	return to_write_data